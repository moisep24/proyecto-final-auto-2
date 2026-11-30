
# Tokens reconocidos

> Responsable: Marco1120.
> Definidos en `app/lenguaje/tokens.py`.

## 1. Introducción

Los tokens son las unidades básicas que componen el lenguaje SmartHome. El analizador léxico identifica estas unidades dentro del código fuente y las clasifica de acuerdo con su tipo.

Cada token contiene cuatro atributos:

- `tipo`: categoría del token.
- `lexema`: texto reconocido.
- `linea`: número de línea donde aparece.
- `columna`: posición donde comienza el token.

La estructura se encuentra definida mediante la clase `Token` en `app/lenguaje/tokens.py`.

## 2. Tabla de tokens

| Token | Patrón o descripción | Ejemplo |
|---|---|---|
| ENCENDER | Palabra reservada | `ENCENDER` |
| APAGAR | Palabra reservada | `APAGAR` |
| ACTIVAR | Palabra reservada | `ACTIVAR` |
| DESACTIVAR | Palabra reservada | `DESACTIVAR` |
| ABRIR | Palabra reservada | `ABRIR` |
| CERRAR | Palabra reservada | `CERRAR` |
| CONSULTAR | Palabra reservada | `CONSULTAR` |
| LISTAR | Palabra reservada | `LISTAR` |
| NOTIFICAR | Palabra reservada | `NOTIFICAR` |
| ENVIAR | Palabra reservada | `ENVIAR` |
| DISPOSITIVOS | Palabra reservada | `DISPOSITIVOS` |
| CORREO | Palabra reservada | `CORREO` |
| A | Palabra reservada | `A` |
| MENSAJE | Palabra reservada | `MENSAJE` |
| SI | Palabra reservada | `SI` |
| ENTONCES | Palabra reservada | `ENTONCES` |
| ESTADO | Valores de estado: ENCENDIDO, APAGADO, ACTIVADA, DESACTIVADA, ABIERTA, CERRADA | `ENCENDIDO` |
| IDENTIFICADOR | `[A-Za-z_][A-Za-z0-9_]*`, siempre que no sea una palabra reservada | `luz_sala` |
| CADENA | Texto entre comillas dobles, sin saltos de línea | `"Hola"` |
| IGUAL | Operador de igualdad `==` | `==` |
| DIFERENTE | Operador de desigualdad `!=` | `!=` |
| SALTO_LINEA | Salto de línea | `\n` |
| FIN | Indica el final del código fuente | |

Las palabras reservadas se reconocen sin importar si están escritas en mayúsculas o minúsculas. Los identificadores conservan el texto original.

Las cadenas se almacenan sin las comillas dobles.

## 3. Autómata finito determinista (AFD)

El analizador léxico utiliza reglas de reconocimiento para identificar los diferentes elementos del lenguaje.

El siguiente esquema representa conceptualmente los estados de reconocimiento:

```text
                          Letra o _
                     ┌─────────────────┐
                     │                 ▼
               ┌──────────┐      ┌───────────────┐
               │  INICIO  │      │ IDENTIFICADOR │
               └──────────┘      └───────────────┘
                     │                 │
                     │                 │ Letra, dígito o _
                     │                 └───────↺
                     │
                     │ "
                     ▼
               ┌──────────┐
               │ CADENA   │
               └──────────┘
                     │
                     │ Texto
                     └───────↺
                     │
                     │ "
                     ▼
               ┌──────────────┐
               │ CADENA FINAL │
               └──────────────┘

Desde INICIO:

  =  → ESPERAR SEGUNDO =
  !  → ESPERAR SEGUNDO =
  \n → SALTO_LINEA
  Espacio o tabulador → IGNORAR
  # al inicio de línea → IGNORAR COMENTARIO
  Otro carácter → ERROR LÉXICO
```

### Explicación de los estados

- INICIO: estado inicial desde el cual comienza el reconocimiento de cada elemento.
- IDENTIFICADOR: reconoce letras, números y guiones bajos. Al terminar, se verifica si el texto corresponde a una palabra reservada o a un identificador.
- CADENA: reconoce el contenido de un texto entre comillas dobles. Si no encuentra la comilla de cierre, genera un error.
- CADENA FINAL: representa una cadena correctamente cerrada.
- ESPERAR SEGUNDO =: comprueba que el siguiente carácter complete el operador `==` o `!=`, según el carácter inicial.
- COMENTARIO: ignora el contenido de una línea que comienza con `#`.

Los espacios y tabuladores se ignoran, mientras que los saltos de línea se reconocen como tokens `SALTO_LINEA`.

El token `FIN` se agrega al terminar el análisis del código fuente.

**Nota:** este esquema describe las reglas previstas en el contrato del Lexer; no representa una implementación ya terminada del autómata.

## 4. Ejemplos de reconocimiento

Entrada:

```text
ENCENDER luz_sala
```

Tokens esperados:

| Tipo | Lexema |
|---|---|
| ENCENDER | ENCENDER |
| IDENTIFICADOR | luz_sala |
| FIN | |

Entrada:

```text
SI luz_sala == ENCENDIDO ENTONCES APAGAR luz_sala
```

Se reconocen los siguientes elementos:

- SI: palabra reservada.
- luz_sala: identificador.
- ==: operador de igualdad.
- ENCENDIDO: estado.
- ENTONCES: palabra reservada.
- APAGAR: palabra reservada.
- luz_sala: identificador.
- FIN: final del código.

## 5. Errores léxicos

El analizador léxico debe identificar caracteres o cadenas que no cumplen las reglas del lenguaje.

Las líneas que comienzan con el carácter `#` se consideran comentarios y no generan tokens para el Parser.

| Entrada | Error esperado |
|---|---|
| `ENCENDER luz_sala@` | Carácter '@' no reconocido (línea 1, columna 18). |
| `NOTIFICAR "hola` | Cadena sin cerrar. |

Los comentarios se ignoran durante el análisis léxico.

Los errores léxicos se representan mediante la excepción `ErrorLexico`, que almacena el mensaje, la línea y la columna donde ocurre el problema.

## 6. Importancia de los tokens en el compilador

Los tokens permiten separar el código fuente en unidades que pueden ser procesadas por las siguientes etapas del compilador.

Su función es facilitar la comunicación entre el analizador léxico y el analizador sintáctico, ya que el Parser recibe una lista de tokens y utiliza sus tipos para verificar que las instrucciones cumplan con la gramática del lenguaje.
