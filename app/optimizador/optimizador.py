"""Optimizador de IR.  RESPONSABLE: Uriel-tech302   RAMA: feature/optimizer

Entrada: lista de InstrIR.   Salida: nueva lista de InstrIR (no modificar la original).

Optimización 1. Eliminación de instrucciones redundantes
    SET_STATE luz_sala ENCENDIDO
    SET_STATE luz_sala ENCENDIDO      ->  se elimina la segunda
  Válida porque SET_STATE es una asignación idempotente: aplicarla dos veces
  deja el mismo estado que aplicarla una.

Optimización 2. Eliminación de asignaciones sobrescritas
    SET_STATE luz_sala ENCENDIDO      ->  se elimina
    SET_STATE luz_sala APAGADO
  Válida solo si entre las dos NO hay una lectura del dispositivo (GET_STATE,
  COMPARE, LIST) ni un efecto externo (NOTIFY, SEND_EMAIL), porque esas
  instrucciones podrían observar el estado intermedio.

Reglas que NO se pueden romper (las revisa tests/test_optimizador.py):
  - NOTIFY y SEND_EMAIL nunca se eliminan ni se reordenan.
  - Nunca optimizar a través de LABEL o JUMP_IF_FALSE: trabajar por bloques
    básicos (secuencias sin saltos). Así no se rompe el condicional.
  - Ejecutar el IR original y el optimizado debe dejar los mismos estados finales.

Además devuelve, para mostrar en la interfaz, una lista de qué se eliminó y por qué.
"""

from app.ir.instrucciones import CONTROL, EFECTOS_EXTERNOS, LECTURAS, InstrIR, OpIR  # noqa: F401

def optimizar(ir: list[InstrIR]) -> tuple[list[InstrIR], list[str]]:
    """Devuelve (ir_optimizado, cambios). `cambios` son frases como
    'Línea 2: SET_STATE luz_sala ENCENDIDO eliminada (redundante)'."""
    eliminadas: dict[int, str] = {}  # índice original -> motivo

    def optimizar_bloque(bloque: list[int]) -> None:
        # pendiente: dispositivo -> índice del último SET_STATE aún vivo.
        pendiente: dict[str, int] = {}
        for pos in bloque:
            instr = ir[pos]
            if instr.op == OpIR.SET_STATE:
                disp, estado = instr.args
                if disp in pendiente:
                    anterior = pendiente[disp]
                    if ir[anterior].args[1] == estado:
                        # 1. Redundante: mismo estado, se quita la segunda.
                        eliminadas[pos] = f"Línea {pos + 1}: {instr} eliminada (redundante)"
                    else:
                        # 2. Sobrescrita: la primera ya nadie la ve, se quita.
                        eliminadas[anterior] = (
                            f"Línea {anterior + 1}: {ir[anterior]} eliminada (sobrescrita)"
                        )
                        pendiente[disp] = pos
                else:
                    pendiente[disp] = pos
            elif instr.op in LECTURAS:
                # Una lectura puede ver el estado intermedio: corta la optimización.
                if instr.op == OpIR.LIST:
                    pendiente.clear()
                else:  # GET_STATE / COMPARE leen un solo dispositivo
                    pendiente.pop(instr.args[0], None)
            elif instr.op in EFECTOS_EXTERNOS:
                # NOTIFY / SEND_EMAIL son observables: cortan la optimización.
                pendiente.clear()

    # Partir en bloques básicos: nunca optimizar a través de CONTROL.
    bloque: list[int] = []
    for pos, instr in enumerate(ir):
        if instr.op in CONTROL:
            optimizar_bloque(bloque)
            bloque = []
        else:
            bloque.append(pos)
    optimizar_bloque(bloque)

    optimizado = [instr for pos, instr in enumerate(ir) if pos not in eliminadas]
    cambios = [eliminadas[pos] for pos in sorted(eliminadas)]
    return optimizado, cambios