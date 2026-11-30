
# Diseño del Árbol Sintáctico Abstracto (AST)

> Responsable: Marco1120.
> Nodos definidos en `app/lenguaje/ast.py`.

## 1. Descripción general

El Árbol Sintáctico Abstracto (AST) es una representación estructurada del código fuente después de realizar el análisis sintáctico.

Su objetivo es organizar las instrucciones del lenguaje SmartHome mediante nodos que representan comandos, consultas, notificaciones, correos electrónicos, comparaciones y condicionales.

El Parser construye este árbol a partir de los tokens generados por el analizador léxico. Posteriormente, el analizador semántico y el generador de código intermedio pueden recorrer sus nodos para procesar las instrucciones.

## 2. Estructura de los nodos

Todos los nodos heredan de la clase base `Nodo`, que contiene el atributo `linea`, utilizado para identificar la línea del código fuente donde se encuentra la instrucción.

| Nodo | Campos principales | Descripción |
|---|---|---|
| Nodo | linea | Clase base de los nodos del AST. |
| Programa | instrucciones | Contiene la lista de instrucciones del programa. |
| Comando | operacion, dispositivo | Representa ENCENDER, APAGAR, ACTIVAR, DESACTIVAR, ABRIR o CERRAR. |
| Consultar | dispositivo | Representa una consulta de un dispositivo. |
| Listar | linea | Representa la instrucción LISTAR DISPOSITIVOS. |
| Notificar | mensaje | Contiene el mensaje de una notificación. |
| EnviarCorreo | destinatario, mensaje | Contiene el destinatario y el contenido del correo. |
| Comparacion | dispositivo, operador, valor | Representa una comparación entre un dispositivo y un estado. |
| Condicional | condicion, entonces | Contiene la comparación y la instrucción que se ejecutará. |

## 3. Descripción de los nodos

### Programa

Es el nodo principal del árbol. Almacena todas las instrucciones que forman parte del código fuente.

Ejemplo:

```text
ENCENDER luz_sala
CONSULTAR alarma1
```

Su estructura contiene una lista de nodos dentro del atributo `instrucciones`.

### Comando

Representa las operaciones que permiten modificar el estado de un dispositivo.

Ejemplo:

```text
ENCENDER luz_sala
```

Campos:
- `operacion`: contiene la acción que se realizará.
- `dispositivo`: identifica el dispositivo que será controlado.

### Consultar

Representa una instrucción para consultar el estado de un dispositivo.

Ejemplo:

```text
CONSULTAR ventilador1
```

Campo:
- `dispositivo`: identifica el dispositivo que se consultará.

### Listar

Representa la solicitud para mostrar todos los dispositivos registrados.

Ejemplo:

```text
LISTAR DISPOSITIVOS
```

### Notificar

Representa una notificación que contiene un mensaje de texto.

Ejemplo:

```text
NOTIFICAR "La puerta está abierta"
```

Campo:
- `mensaje`: contiene el texto de la notificación.

### EnviarCorreo

Representa una instrucción para enviar un correo electrónico.

Ejemplo:

```text
ENVIAR CORREO A "admin@casa.com" MENSAJE "Todo en orden"
```

Campos:
- `destinatario`: dirección de correo electrónico.
- `mensaje`: contenido del correo.

### Comparacion

Representa una condición que compara el estado de un dispositivo con un valor determinado.

Ejemplo:

```text
luz_sala == ENCENDIDO
```

Campos:
- `dispositivo`: nombre del dispositivo.
- `operador`: operador de comparación (`==` o `!=`).
- `valor`: estado que se desea comparar.

### Condicional

Representa una instrucción que ejecuta otra instrucción simple cuando se cumple una condición.

Ejemplo:

```text
SI luz_sala == ENCENDIDO ENTONCES APAGAR luz_sala
```

Campos:
- `condicion`: contiene un nodo `Comparacion`.
- `entonces`: contiene el nodo correspondiente a la instrucción que se ejecutará.

## 4. Ejemplo de representación del AST

Código fuente:

```text
SI luz_sala == ENCENDIDO ENTONCES APAGAR luz_sala
```

Representación conceptual:

```text
Programa
└── Condicional
    ├── condicion: Comparacion
    │   ├── dispositivo: luz_sala
    │   ├── operador: ==
    │   └── valor: ENCENDIDO
    └── entonces: Comando
        ├── operacion: APAGAR
        └── dispositivo: luz_sala
```

Esta estructura permite que las siguientes etapas del compilador accedan fácilmente a cada parte de la instrucción.

## 5. Conversión del AST a diccionario

El archivo `app/lenguaje/ast.py` incluye la función `a_dict()`, que convierte los nodos del árbol en diccionarios y listas.

Esta función permite representar el AST en una estructura compatible con JSON, facilitando su visualización y utilización desde la interfaz del sistema.

## 6. Importancia del AST en el compilador

El AST funciona como una representación intermedia entre el análisis sintáctico y las siguientes etapas del compilador.

Sus principales beneficios son:

- Organiza las instrucciones del lenguaje.
- Facilita la validación semántica.
- Permite generar código intermedio.
- Simplifica el procesamiento de las instrucciones.
- Facilita la representación visual del programa.

## Resumen de nodos del AST

La siguiente tabla presenta los nodos principales que conforman el árbol sintáctico abstracto:

| Nodo | Campos | Instrucción |
|---|---|---|
| Programa | instrucciones | Todo el código |
| Comando | operacion, dispositivo | ENCENDER luz_sala |
| Consultar | dispositivo | CONSULTAR luz_sala |
| Listar | — | LISTAR DISPOSITIVOS |
| Notificar | mensaje | NOTIFICAR "x" |
| EnviarCorreo | destinatario, mensaje | ENVIAR CORREO A "a@b.c" MENSAJE "x" |
| Condicional | condicion, entonces | SI ... ENTONCES ... |
| Comparacion | dispositivo, operador, valor | luz_sala == ENCENDIDO |