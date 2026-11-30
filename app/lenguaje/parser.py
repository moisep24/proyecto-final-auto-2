
"""Analizador sintáctico descendente recursivo.
RESPONSABLE: Marco1120
RAMA: feature/parser
"""

from app.errores import ErrorSintactico
from app.lenguaje import ast
from app.lenguaje.tokens import COMANDOS_DE_CONTROL, TipoToken, Token


class Parser:
    """Analiza una lista de tokens y construye un AST."""

    def __init__(self, tokens: list[Token]):
        if not tokens:
            raise ErrorSintactico("La lista de tokens está vacía")

        self.tokens = tokens
        self.posicion = 0

    def _actual(self) -> Token:
        return self.tokens[min(self.posicion, len(self.tokens) - 1)]

    def _avanzar(self) -> Token:
        token = self._actual()
        if token.tipo != TipoToken.FIN:
            self.posicion += 1
        return token

    def _error(self, mensaje: str, token: Token | None = None):
        token = token or self._actual()
        raise ErrorSintactico(
            mensaje,
            linea=token.linea,
            columna=token.columna
        )

    def _consumir(self, tipo: TipoToken, mensaje: str) -> Token:
        if self._actual().tipo == tipo:
            return self._avanzar()
        self._error(mensaje)

    def parsear(self) -> ast.Programa:
        linea = self._actual().linea
        instrucciones = []

        while self._actual().tipo == TipoToken.SALTO_LINEA:
            self._avanzar()

        while self._actual().tipo != TipoToken.FIN:
            instrucciones.append(self._instruccion())

            if self._actual().tipo == TipoToken.SALTO_LINEA:
                while self._actual().tipo == TipoToken.SALTO_LINEA:
                    self._avanzar()
            elif self._actual().tipo != TipoToken.FIN:
                self._error(
                    "Se esperaba un salto de línea o el final del programa"
                )

        return ast.Programa(instrucciones, linea=linea)

    def _instruccion(self):
        tipo = self._actual().tipo

        if tipo in COMANDOS_DE_CONTROL:
            return self._control()

        if tipo == TipoToken.CONSULTAR:
            return self._consultar()

        if tipo == TipoToken.LISTAR:
            return self._listar()

        if tipo == TipoToken.NOTIFICAR:
            return self._notificar()

        if tipo == TipoToken.ENVIAR:
            return self._enviar_correo()

        if tipo == TipoToken.SI:
            return self._condicional()

        self._error(
            f"Instrucción no reconocida: '{self._actual().lexema}'"
        )

    def _control(self) -> ast.Comando:
        operacion = self._avanzar()

        dispositivo = self._consumir(
            TipoToken.IDENTIFICADOR,
            f"Se esperaba un identificador de dispositivo "
            f"después de {operacion.lexema.upper()}",
        )

        return ast.Comando(
            operacion.lexema.upper(),
            dispositivo.lexema,
            linea=operacion.linea
        )

    def _consultar(self) -> ast.Consultar:
        inicio = self._avanzar()

        dispositivo = self._consumir(
            TipoToken.IDENTIFICADOR,
            "Se esperaba un identificador de dispositivo después de CONSULTAR",
        )

        return ast.Consultar(
            dispositivo.lexema,
            linea=inicio.linea
        )

    def _listar(self) -> ast.Listar:
        inicio = self._avanzar()

        self._consumir(
            TipoToken.DISPOSITIVOS,
            "Se esperaba DISPOSITIVOS después de LISTAR",
        )

        return ast.Listar(linea=inicio.linea)

    def _notificar(self) -> ast.Notificar:
        inicio = self._avanzar()

        mensaje = self._consumir(
            TipoToken.CADENA,
            "Se esperaba un mensaje entre comillas después de NOTIFICAR",
        )

        return ast.Notificar(
            mensaje.lexema,
            linea=inicio.linea
        )

    def _enviar_correo(self) -> ast.EnviarCorreo:
        inicio = self._avanzar()

        self._consumir(
            TipoToken.CORREO,
            "Se esperaba CORREO después de ENVIAR"
        )

        self._consumir(
            TipoToken.A,
            "Se esperaba A después de CORREO"
        )

        destinatario = self._consumir(
            TipoToken.CADENA,
            "Se esperaba el destinatario del correo entre comillas",
        )

        self._consumir(
            TipoToken.MENSAJE,
            "Se esperaba MENSAJE después del destinatario",
        )

        mensaje = self._consumir(
            TipoToken.CADENA,
            "Se esperaba el contenido del correo entre comillas",
        )

        return ast.EnviarCorreo(
            destinatario.lexema,
            mensaje.lexema,
            linea=inicio.linea
        )

    def _comparacion(self) -> ast.Comparacion:
        dispositivo = self._consumir(
            TipoToken.IDENTIFICADOR,
            "Se esperaba un identificador de dispositivo en la comparación",
        )

        if self._actual().tipo == TipoToken.IGUAL:
            self._avanzar()
            simbolo = "=="

        elif self._actual().tipo == TipoToken.DIFERENTE:
            self._avanzar()
            simbolo = "!="

        else:
            self._error(
                "Se esperaba un operador == o != en la comparación"
            )

        estado = self._consumir(
            TipoToken.ESTADO,
            "Se esperaba un estado válido después del operador de comparación",
        )

        return ast.Comparacion(
            dispositivo.lexema,
            simbolo,
            estado.lexema.upper(),
            linea=dispositivo.linea
        )

    def _condicional(self) -> ast.Condicional:
        inicio = self._avanzar()

        condicion = self._comparacion()

        self._consumir(
            TipoToken.ENTONCES,
            "Se esperaba ENTONCES después de la comparación",
        )

        entonces = self._instruccion_simple()

        return ast.Condicional(
            condicion,
            entonces,
            linea=inicio.linea
        )

    def _instruccion_simple(self):
        tipo = self._actual().tipo

        if tipo in COMANDOS_DE_CONTROL:
            return self._control()

        if tipo == TipoToken.CONSULTAR:
            return self._consultar()

        if tipo == TipoToken.LISTAR:
            return self._listar()

        if tipo == TipoToken.NOTIFICAR:
            return self._notificar()

        if tipo == TipoToken.ENVIAR:
            return self._enviar_correo()

        self._error(
            "Se esperaba una instrucción simple después de ENTONCES"
        )


def parsear(tokens: list[Token]) -> ast.Programa:
    return Parser(tokens).parsear()
