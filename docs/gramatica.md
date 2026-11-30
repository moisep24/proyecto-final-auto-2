
# Gramática formal

> Responsable: Marco1120

## 1. Descripción general

El lenguaje SmartHome permite controlar dispositivos de una vivienda inteligente mediante instrucciones escritas en lenguaje estructurado. Su gramática define las reglas que deben cumplir las instrucciones para que el analizador sintáctico pueda reconocerlas correctamente.

El análisis sintáctico utiliza un método de descenso recursivo para verificar la estructura de las instrucciones y construir el Árbol Sintáctico Abstracto (AST).

## 2. Gramática EBNF

```ebnf
programa           = { SALTO_LINEA },
                     [ instruccion,
                       { { SALTO_LINEA }, instruccion },
                       { SALTO_LINEA } ],
                     FIN ;

instruccion        = instruccion_simple | condicional ;

instruccion_simple = control | consultar | listar
                   | notificar | enviar_correo ;

control            = ( ENCENDER | APAGAR | ACTIVAR
                     | DESACTIVAR | ABRIR | CERRAR ),
                     IDENTIFICADOR ;

consultar          = CONSULTAR, IDENTIFICADOR ;

listar             = LISTAR, DISPOSITIVOS ;

notificar          = NOTIFICAR, CADENA ;

enviar_correo      = ENVIAR, CORREO, A, CADENA,
                     MENSAJE, CADENA ;

condicional        = SI, comparacion, ENTONCES,
                     instruccion_simple ;

comparacion        = IDENTIFICADOR,
                     ( IGUAL | DIFERENTE ),
                     ESTADO ;
```

## 3. Descripción de las reglas

| Regla | Descripción |
|---|---|
| programa | Contiene una o varias instrucciones separadas por saltos de línea. También permite un programa vacío. |
| instruccion | Puede ser una instrucción simple o un condicional. |
| control | Ejecuta una operación sobre un dispositivo. |
| consultar | Consulta el estado de un dispositivo. |
| listar | Solicita listar todos los dispositivos. |
| notificar | Genera una notificación con un mensaje. |
| enviar_correo | Envía un mensaje a una dirección de correo electrónico. |
| condicional | Ejecuta una instrucción simple cuando se cumple una comparación. |
| comparacion | Compara el estado de un dispositivo mediante los operadores == o !=. |

## 4. Ejemplos válidos e inválidos

| Entrada | Resultado | Motivo |
|---|---|---|
| `ENCENDER luz_sala` | Válida | Control con identificador. |
| `APAGAR luz_cocina` | Válida | Comando de control. |
| `CONSULTAR alarma1` | Válida | Consulta un dispositivo. |
| `LISTAR DISPOSITIVOS` | Válida | Contiene las palabras requeridas. |
| `NOTIFICAR "Hola"` | Válida | Incluye una cadena. |
| `ENVIAR CORREO A "admin@casa.com" MENSAJE "Hola"` | Válida | Cumple la estructura del correo. |
| `SI luz_sala == ENCENDIDO ENTONCES APAGAR luz_sala` | Válida | Condicional correctamente formado. |
| `ENCENDER` | Inválida | Falta el identificador del dispositivo. |
| `LISTAR` | Inválida | Falta la palabra DISPOSITIVOS. |
| `NOTIFICAR` | Inválida | Falta el mensaje. |
| `SI luz_sala ENTONCES APAGAR luz_sala` | Inválida | Falta el operador y el estado. |

## 5. Funcionamiento del analizador sintáctico

La implementación del Parser utiliza el método de descenso recursivo. Este método consiste en analizar los tokens de entrada mediante funciones que representan las diferentes reglas de la gramática.

Cada función verifica que los tokens aparezcan en el orden esperado y construye el nodo correspondiente del AST.

Las principales funciones implementadas son:

- `_programa()`: concepto de la regla inicial del programa.
- `_instruccion()`: identifica el tipo de instrucción.
- `_control()`: analiza los comandos de control.
- `_consultar()`: analiza las consultas.
- `_listar()`: verifica la instrucción LISTAR DISPOSITIVOS.
- `_notificar()`: analiza los mensajes de notificación.
- `_enviar_correo()`: verifica la estructura del envío de correo.
- `_comparacion()`: analiza las comparaciones de dispositivos.
- `_condicional()`: construye las instrucciones condicionales.
- `_consumir()`: verifica y consume el tipo de token esperado.

Para detectar errores sintácticos se utiliza la excepción `ErrorSintactico`, que permite mostrar un mensaje indicando qué elemento se esperaba y en qué línea y columna ocurrió el problema.

## 6. Ejemplo de derivación

Entrada:

```text
APAGAR luz_sala
```

Derivación utilizando la gramática:

```text
programa
  → instruccion
  → instruccion_simple
  → control
  → APAGAR IDENTIFICADOR
  → APAGAR luz_sala
```

El resultado es un nodo `Comando` dentro de un nodo `Programa`.

## 7. Manejo de errores sintácticos

El Parser detecta cuando una instrucción no cumple con las reglas establecidas.

Por ejemplo, para la entrada:

```text
ENCENDER
```

El analizador espera un identificador después del comando ENCENDER. Como no encuentra ese elemento, genera un error sintáctico con el mensaje:

```text
Se esperaba un identificador de dispositivo después de ENCENDER
```

Esto permite identificar los errores de escritura y corregir las instrucciones antes de continuar con las siguientes etapas del compilador.
