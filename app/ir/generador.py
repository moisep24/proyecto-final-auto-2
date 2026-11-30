"""Generador de código intermedio.  RESPONSABLE: JonathanRene   RAMA: feature/ir

Entrada: Programa ya validado + TablaSimbolos (para saber a qué estado lleva cada operación).
Salida:  lista de InstrIR que SIEMPRE termina con HALT.

Traducción (ver app/ir/instrucciones.py y docs/ir.md):
    ENCENDER luz_sala          -> SET_STATE luz_sala ENCENDIDO
    ACTIVAR alarma1            -> SET_STATE alarma1 ACTIVADA
    CONSULTAR luz_sala         -> GET_STATE luz_sala
    LISTAR DISPOSITIVOS        -> LIST
    NOTIFICAR "hola"           -> NOTIFY "hola"
    ENVIAR CORREO A "a@b.c" MENSAJE "x" -> SEND_EMAIL "a@b.c" "x"
    SI x == E ENTONCES instr   -> COMPARE x == E
                                  JUMP_IF_FALSE L<n>
                                  <instr traducida>
                                  LABEL L<n>
Usa un contador para que cada condicional tenga su propia etiqueta (L1, L2, ...).
Guarda en cada InstrIR la `linea` del nodo que la generó.
"""

from app.ir.instrucciones import InstrIR, OpIR
from app.lenguaje import ast
from app.semantica.tabla_simbolos import TablaSimbolos


class _GeneradorIR:
    def __init__(self, tabla: TablaSimbolos) -> None:
        self.tabla = tabla
        self.instrucciones: list[InstrIR] = []
        self._contador_etiquetas = 0

    def _nueva_etiqueta(self) -> str:
        self._contador_etiquetas += 1
        return f"L{self._contador_etiquetas}"

    def emitir(self, op: OpIR, args: tuple = (), linea: int = 0) -> None:
        self.instrucciones.append(InstrIR(op=op, args=args, linea=linea))

    def visitar(self, nodo: ast.Nodo, linea_heredada: int = 0) -> None:
        linea = nodo.linea or linea_heredada

        if isinstance(nodo, ast.Comando):
            estado = self.tabla.estado_resultante(nodo.dispositivo, nodo.operacion)
            self.emitir(OpIR.SET_STATE, (nodo.dispositivo, estado), linea=linea)

        elif isinstance(nodo, ast.Consultar):
            self.emitir(OpIR.GET_STATE, (nodo.dispositivo,), linea=linea)

        elif isinstance(nodo, ast.Listar):
            self.emitir(OpIR.LIST, (), linea=linea)

        elif isinstance(nodo, ast.Notificar):
            self.emitir(OpIR.NOTIFY, (nodo.mensaje,), linea=linea)

        elif isinstance(nodo, ast.EnviarCorreo):
            self.emitir(OpIR.SEND_EMAIL, (nodo.destinatario, nodo.mensaje), linea=linea)

        elif isinstance(nodo, ast.Condicional):
            etiqueta = self._nueva_etiqueta()
            comp = nodo.condicion
            self.emitir(
                OpIR.COMPARE,
                (comp.dispositivo, comp.operador, comp.valor),
                linea=linea,
            )
            self.emitir(OpIR.JUMP_IF_FALSE, (etiqueta,), linea=linea)
            self.visitar(nodo.entonces, linea_heredada=linea)
            self.emitir(OpIR.LABEL, (etiqueta,), linea=linea)

        else:
            raise ValueError(f"Nodo AST no soportado en generación de IR: {type(nodo).__name__}")


def generar(programa: ast.Programa, tabla: TablaSimbolos) -> list[InstrIR]:
    gen = _GeneradorIR(tabla)
    for instr in programa.instrucciones:
        gen.visitar(instr)
    gen.emitir(OpIR.HALT, ())
    return gen.instrucciones