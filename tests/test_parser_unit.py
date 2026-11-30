
import pytest

from app.errores import ErrorSintactico
from app.lenguaje import ast
from app.lenguaje.parser import parsear
from app.lenguaje.tokens import TipoToken, Token


def token(tipo, lexema, linea=1, columna=1):
    return Token(tipo, lexema, linea, columna)


# PRUEBA 1: Comando de control
def test_comando():
    tokens = [
        token(TipoToken.APAGAR, "APAGAR"),
        token(TipoToken.IDENTIFICADOR, "luz_sala", columna=8),
        token(TipoToken.FIN, "", columna=16),
    ]

    programa = parsear(tokens)

    assert programa.instrucciones == [
        ast.Comando("APAGAR", "luz_sala", linea=1)
    ]


# PRUEBA 2: Listar y consultar dispositivos
def test_listar_y_consultar():
    tokens = [
        token(TipoToken.LISTAR, "LISTAR"),
        token(TipoToken.DISPOSITIVOS, "DISPOSITIVOS"),
        token(TipoToken.SALTO_LINEA, "\n"),
        token(TipoToken.CONSULTAR, "CONSULTAR", linea=2),
        token(TipoToken.IDENTIFICADOR, "alarma1", linea=2),
        token(TipoToken.FIN, "", linea=2),
    ]

    programa = parsear(tokens)

    assert isinstance(programa.instrucciones[0], ast.Listar)
    assert programa.instrucciones[1] == ast.Consultar(
        "alarma1", linea=2
    )


# PRUEBA 3: Enviar correo
def test_enviar_correo():
    tokens = [
        token(TipoToken.ENVIAR, "ENVIAR"),
        token(TipoToken.CORREO, "CORREO"),
        token(TipoToken.A, "A"),
        token(TipoToken.CADENA, "admin@casa.com"),
        token(TipoToken.MENSAJE, "MENSAJE"),
        token(TipoToken.CADENA, "Hola"),
        token(TipoToken.FIN, ""),
    ]

    programa = parsear(tokens)

    assert programa.instrucciones[0] == ast.EnviarCorreo(
        "admin@casa.com", "Hola", linea=1
    )


# PRUEBA 4: Condicional
def test_condicional():
    tokens = [
        token(TipoToken.SI, "SI"),
        token(TipoToken.IDENTIFICADOR, "luz_sala"),
        token(TipoToken.IGUAL, "=="),
        token(TipoToken.ESTADO, "ENCENDIDO"),
        token(TipoToken.ENTONCES, "ENTONCES"),
        token(TipoToken.APAGAR, "APAGAR"),
        token(TipoToken.IDENTIFICADOR, "luz_sala"),
        token(TipoToken.FIN, ""),
    ]

    programa = parsear(tokens)

    condicion = programa.instrucciones[0]

    assert isinstance(condicion, ast.Condicional)
    assert condicion.condicion.dispositivo == "luz_sala"
    assert condicion.condicion.valor == "ENCENDIDO"
    assert condicion.entonces.operacion == "APAGAR"


# PRUEBA 5: Error por falta de identificador
def test_error_falta_identificador():
    tokens = [
        token(TipoToken.ENCENDER, "ENCENDER"),
        token(TipoToken.FIN, ""),
    ]

    with pytest.raises(ErrorSintactico):
        parsear(tokens)


# PRUEBA 6: Error por LISTAR sin DISPOSITIVOS
def test_error_listar_sin_dispositivos():
    tokens = [
        token(TipoToken.LISTAR, "LISTAR"),
        token(TipoToken.FIN, ""),
    ]

    with pytest.raises(ErrorSintactico):
        parsear(tokens)


# PRUEBA 7: Notificación
def test_notificar():
    tokens = [
        token(TipoToken.NOTIFICAR, "NOTIFICAR"),
        token(TipoToken.CADENA, "Hola desde SmartHome"),
        token(TipoToken.FIN, ""),
    ]

    programa = parsear(tokens)

    assert programa.instrucciones[0] == ast.Notificar(
        "Hola desde SmartHome", linea=1
    )


# PRUEBA 8: Comparación diferente (!=)
def test_condicional_diferente():
    tokens = [
        token(TipoToken.SI, "SI"),
        token(TipoToken.IDENTIFICADOR, "alarma1"),
        token(TipoToken.DIFERENTE, "!="),
        token(TipoToken.ESTADO, "ACTIVADA"),
        token(TipoToken.ENTONCES, "ENTONCES"),
        token(TipoToken.NOTIFICAR, "NOTIFICAR"),
        token(TipoToken.CADENA, "Alarma desactivada"),
        token(TipoToken.FIN, ""),
    ]

    programa = parsear(tokens)
    condicion = programa.instrucciones[0]

    assert isinstance(condicion, ast.Condicional)
    assert condicion.condicion.operador == "!="
    assert condicion.condicion.valor == "ACTIVADA"
    assert condicion.entonces.mensaje == "Alarma desactivada"


# PRUEBA 9: Error por falta de mensaje
def test_error_notificar_sin_mensaje():
    tokens = [
        token(TipoToken.NOTIFICAR, "NOTIFICAR"),
        token(TipoToken.FIN, ""),
    ]

    with pytest.raises(ErrorSintactico):
        parsear(tokens)


# PRUEBA 10: Error por operador incorrecto
def test_error_operador_condicional():
    tokens = [
        token(TipoToken.SI, "SI"),
        token(TipoToken.IDENTIFICADOR, "luz_sala"),
        token(TipoToken.ESTADO, "ENCENDIDO"),
        token(TipoToken.ENTONCES, "ENTONCES"),
        token(TipoToken.APAGAR, "APAGAR"),
        token(TipoToken.IDENTIFICADOR, "luz_sala"),
        token(TipoToken.FIN, ""),
    ]

    with pytest.raises(ErrorSintactico):
        parsear(tokens)


# PRUEBA 11: Programa vacío
def test_programa_vacio():
    tokens = [
        token(TipoToken.FIN, "")
    ]

    programa = parsear(tokens)

    assert isinstance(programa, ast.Programa)
    assert programa.instrucciones == []


# PRUEBA 12: Saltos de línea iniciales
def test_saltos_linea_iniciales():
    tokens = [
        token(TipoToken.SALTO_LINEA, "\n"),
        token(TipoToken.APAGAR, "APAGAR", linea=2),
        token(TipoToken.IDENTIFICADOR, "luz_sala", linea=2),
        token(TipoToken.FIN, "", linea=2),
    ]

    programa = parsear(tokens)

    assert len(programa.instrucciones) == 1
    assert programa.instrucciones[0].dispositivo == "luz_sala"


# PRUEBA 13: Saltos de línea finales
def test_saltos_linea_finales():
    tokens = [
        token(TipoToken.APAGAR, "APAGAR"),
        token(TipoToken.IDENTIFICADOR, "luz_sala"),
        token(TipoToken.SALTO_LINEA, "\n"),
        token(TipoToken.FIN, ""),
    ]

    programa = parsear(tokens)

    assert len(programa.instrucciones) == 1


# PRUEBA 14: Error con instrucción desconocida
def test_error_instruccion_desconocida():
    tokens = [
        token(TipoToken.IDENTIFICADOR, "desconocido"),
        token(TipoToken.FIN, ""),
    ]

    with pytest.raises(ErrorSintactico):
        parsear(tokens)
