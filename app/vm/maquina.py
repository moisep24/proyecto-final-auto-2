"""Máquina virtual que ejecuta el IR.  RESPONSABLE: Uriel-tech302   RAMA: feature/executor

Recorre la lista de InstrIR con un contador de programa (pc) y un registro `flag`.

Para cada instrucción:
  SET_STATE d E      -> valida que E sea un estado válido de d, llama
                        tabla.actualizar_estado(d, E) y agrega un resultado
  GET_STATE d        -> agrega {"tipo": "consulta", "mensaje": "luz_sala está ENCENDIDO"}
  COMPARE d op E     -> flag = (tabla.estado(d) == E)   (o != según op)
  JUMP_IF_FALSE L    -> si not flag: pc = posición de LABEL L
  LABEL L            -> no hace nada
  LIST               -> agrega {"tipo": "lista", "mensaje": ..., "datos": tabla.a_lista()}
  NOTIFY msg         -> servicios.notificar(msg) y agrega un resultado
  SEND_EMAIL d m     -> servicios.enviar_correo(d, m) y agrega un resultado
  HALT               -> termina

Cada resultado es un dict: {"tipo": "...", "mensaje": "...", "linea": n}.
Errores en tiempo de ejecución (por ejemplo, falla el SMTP) -> ErrorEjecucion.
"""

from typing import Protocol

from app.errores import ErrorEjecucion  # noqa: F401
from app.ir.instrucciones import InstrIR, OpIR  # noqa: F401
from app.semantica.tabla_simbolos import TablaSimbolos


class Servicios(Protocol):
    """Lo que la VM puede pedir al exterior. La API le pasa la implementación real."""

    def notificar(self, mensaje: str) -> None: ...

    def enviar_correo(self, destinatario: str, mensaje: str) -> None: ...


class MaquinaVirtual:
    def __init__(self, tabla: TablaSimbolos, servicios: Servicios):
        self.tabla = tabla
        self.servicios = servicios

    def ejecutar(self, ir: list[InstrIR]) -> list[dict]:
        resultados: list[dict] = []
        # Tabla etiqueta -> posición, para que JUMP_IF_FALSE salte en O(1).
        etiquetas = {i.args[0]: pos for pos, i in enumerate(ir) if i.op == OpIR.LABEL}
        pc = 0
        flag = False
        pasos = 0
        while pc < len(ir):
            pasos += 1
            if pasos > 10_000:
                raise ErrorEjecucion("Bucle infinito: demasiadas instrucciones ejecutadas")
            instr = ir[pc]
            op, args, linea = instr.op, instr.args, instr.linea

            if op == OpIR.HALT:
                return resultados

            if op == OpIR.LABEL:
                pc += 1
                continue

            if op == OpIR.SET_STATE:
                disp, estado = args
                try:
                    validos = self.tabla.estados_validos(disp)
                except (KeyError, ValueError) as e:
                    raise ErrorEjecucion(f"El dispositivo '{disp}' no existe") from e
                if estado not in validos:
                    raise ErrorEjecucion(
                        f"Estado '{estado}' no válido para '{disp}' (válidos: {', '.join(validos)})"
                    )
                self.tabla.actualizar_estado(disp, estado)
                resultados.append({"tipo": "estado", "mensaje": f"{disp} está {estado}", "linea": linea})
                pc += 1
                continue

            if op == OpIR.GET_STATE:
                disp = args[0]
                try:
                    estado = self.tabla.estado(disp)
                except KeyError as e:
                    raise ErrorEjecucion(f"El dispositivo '{disp}' no existe") from e
                resultados.append({"tipo": "consulta", "mensaje": f"{disp} está {estado}", "linea": linea})
                pc += 1
                continue

            if op == OpIR.COMPARE:
                disp, operador, estado = args
                try:
                    actual = self.tabla.estado(disp)
                except KeyError as e:
                    raise ErrorEjecucion(f"El dispositivo '{disp}' no existe") from e
                if operador == "==":
                    flag = actual == estado
                elif operador == "!=":
                    flag = actual != estado
                else:
                    raise ErrorEjecucion(f"Operador de comparación no válido: '{operador}'")
                pc += 1
                continue

            if op == OpIR.JUMP_IF_FALSE:
                etiqueta = args[0]
                if etiqueta not in etiquetas:
                    raise ErrorEjecucion(f"Etiqueta no encontrada: '{etiqueta}'")
                pc = etiquetas[etiqueta] if not flag else pc + 1
                continue

            if op == OpIR.LIST:
                datos = self.tabla.a_lista()
                resultados.append(
                    {"tipo": "lista", "mensaje": ", ".join(f"{d['id']} está {d['estado']}" for d in datos), "datos": datos, "linea": linea}
                )
                pc += 1
                continue

            if op == OpIR.NOTIFY:
                mensaje = args[0]
                try:
                    self.servicios.notificar(mensaje)
                except ErrorEjecucion:
                    raise
                except Exception as e:
                    raise ErrorEjecucion(f"No se pudo notificar: {e}") from e
                resultados.append({"tipo": "notificacion", "mensaje": mensaje, "linea": linea})
                pc += 1
                continue

            if op == OpIR.SEND_EMAIL:
                destinatario, mensaje = args
                # enviar_correo ya lanza ErrorEjecucion si falla el SMTP; se deja pasar.
                self.servicios.enviar_correo(destinatario, mensaje)
                resultados.append(
                    {"tipo": "correo", "mensaje": f"Correo enviado a {destinatario}: {mensaje}", "linea": linea}
                )
                pc += 1
                continue

            raise ErrorEjecucion(f"Instrucción no reconocida: {op}")
        return resultados