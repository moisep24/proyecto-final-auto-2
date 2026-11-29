"""Análisis semántico.  RESPONSABLE: JonathanRene   RAMA: feature/semantic

Recorre el AST y verifica que cada instrucción tenga sentido. No modifica nada.
"""

import re

from app.errores import ErrorSemantico
from app.lenguaje import ast
from app.semantica.tabla_simbolos import TablaSimbolos

_CORREO_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validar_dispositivo(ident: str, tabla: TablaSimbolos, linea: int | None) -> None:
    if not tabla.existe(ident):
        raise ErrorSemantico(f"El dispositivo '{ident}' no existe", linea=linea)


def _validar_comparacion(comp: ast.Comparacion, tabla: TablaSimbolos, linea: int | None) -> None:
    _validar_dispositivo(comp.dispositivo, tabla, linea)
    if comp.operador not in ("==", "!="):
        raise ErrorSemantico(
            f"Operador de comparación no soportado: '{comp.operador}'",
            linea=linea,
        )
    estados = tabla.estados_validos(comp.dispositivo)
    if comp.valor not in estados:
        tipo = tabla.tipo(comp.dispositivo)
        raise ErrorSemantico(
            f"{comp.dispositivo} ({tipo}) no puede estar {comp.valor}",
            linea=linea,
        )


def _validar_instruccion(nodo: ast.Nodo, tabla: TablaSimbolos) -> None:
    linea = nodo.linea or None

    if isinstance(nodo, ast.Comando):
        _validar_dispositivo(nodo.dispositivo, tabla, linea)
        if nodo.operacion not in tabla.operaciones(nodo.dispositivo):
            tipo = tabla.tipo(nodo.dispositivo)
            raise ErrorSemantico(
                f"La operación {nodo.operacion} no es válida para {nodo.dispositivo} ({tipo})",
                linea=linea,
            )

    elif isinstance(nodo, ast.Consultar):
        _validar_dispositivo(nodo.dispositivo, tabla, linea)

    elif isinstance(nodo, ast.Listar):
        return

    elif isinstance(nodo, ast.Notificar):
        if not nodo.mensaje or not nodo.mensaje.strip():
            raise ErrorSemantico("El mensaje de NOTIFICAR no puede estar vacío", linea=linea)

    elif isinstance(nodo, ast.EnviarCorreo):
        if not nodo.destinatario or not _CORREO_RE.match(nodo.destinatario.strip()):
            raise ErrorSemantico(
                f"Destinatario de correo inválido: '{nodo.destinatario}'",
                linea=linea,
            )
        if not nodo.mensaje or not nodo.mensaje.strip():
            raise ErrorSemantico("El mensaje del correo no puede estar vacío", linea=linea)

    elif isinstance(nodo, ast.Condicional):
        _validar_comparacion(nodo.condicion, tabla, linea)
        entonces = nodo.entonces
        if entonces.linea == 0 and nodo.linea:
            entonces.linea = nodo.linea
        _validar_instruccion(entonces, tabla)

    else:
        raise ErrorSemantico(
            f"Instrucción no reconocida en análisis semántico: {type(nodo).__name__}",
            linea=linea,
        )


def validar(programa: ast.Programa, tabla: TablaSimbolos) -> None:
    for instruccion in programa.instrucciones:
        _validar_instruccion(instruccion, tabla)