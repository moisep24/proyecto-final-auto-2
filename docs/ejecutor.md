# Máquina virtual

> **Responsable:** Uriel Espinoza de la Rosa (`Uriel-tech302`)  
> **Número de control:** 22161681

La máquina virtual (`app/vm/maquina.py`, clase `MaquinaVirtual`) ejecuta la lista de instrucciones intermedias (`InstrIR`) que produce el generador de IR, ya optimizada.

## Cómo funciona

- **Contador de programa (`pc`):** índice de la instrucción que se está ejecutando. Empieza en 0 y avanza de uno en uno, salvo cuando un salto lo mueve.
- **Registro `flag`:** guarda el resultado del último `COMPARE` (`True` o `False`). Lo usa `JUMP_IF_FALSE` para decidir si salta.
- **Tabla de etiquetas:** antes de ejecutar se construye un diccionario `etiqueta -> posición` con todas las instrucciones `LABEL`, así el salto es directo y no hay que buscar la etiqueta cada vez.
- **Límite de pasos:** si se ejecutan más de 10 000 instrucciones se lanza `ErrorEjecucion` (protección contra bucles infinitos).

## Qué hace cada instrucción

| Instrucción | Efecto |
| --- | --- |
| `SET_STATE d E` | Valida que `E` sea un estado válido de `d` (`tabla.estados_validos`); si no, `ErrorEjecucion`. Llama `tabla.actualizar_estado(d, E)` y agrega un resultado `{"tipo": "estado", "mensaje": "d está E"}`. |
| `GET_STATE d` | Agrega `{"tipo": "consulta", "mensaje": "d está <estado>"}`. No cambia el estado. |
| `COMPARE d op E` | `flag = (tabla.estado(d) == E)` si `op` es `==`, o `!=` si es `!=`. Otro operador es `ErrorEjecucion`. |
| `JUMP_IF_FALSE L` | Si `flag` es falso, `pc` salta a la posición de `LABEL L`; si es verdadero, sigue a la siguiente. Etiqueta inexistente es `ErrorEjecucion`. |
| `LABEL L` | No hace nada, solo marca el destino del salto. |
| `LIST` | Agrega `{"tipo": "lista", "mensaje": "...", "datos": tabla.a_lista()}` con todos los dispositivos. |
| `NOTIFY msg` | Llama `servicios.notificar(msg)` y agrega un resultado `{"tipo": "notificacion", "mensaje": msg}`. |
| `SEND_EMAIL d m` | Llama `servicios.enviar_correo(d, m)` y agrega un resultado `{"tipo": "correo", "mensaje": "Correo enviado a d: m"}`. Si falla el SMTP, `enviar_correo` ya lanza `ErrorEjecucion` y se deja pasar. |
| `HALT` | Termina la ejecución y devuelve la lista de resultados. |

Cada resultado es un dict `{"tipo": "...", "mensaje": "...", "linea": n}`.

## Comunicación con la tabla y con los servicios

- **Tabla de símbolos:** la VM solo lee y escribe estados a través de ella (`estado`, `estados_validos`, `actualizar_estado`, `a_lista`). No conoce los tipos de dispositivo por dentro.
- **Servicios:** la VM recibe un objeto `Servicios` con `notificar(mensaje)` y `enviar_correo(destinatario, mensaje)`. En las pruebas se usan `ServiciosFalsos`, que solo guardan las llamadas; en la API se usan los `ServiciosReales`, que guardan la notificación en SQLite y envían el correo por SMTP a Mailpit.

## Errores en tiempo de ejecución

Cualquier problema en esta fase lanza `ErrorEjecucion` (fase `ejecución`): dispositivo inexistente, estado no válido para ese dispositivo, operador de comparación no válido, etiqueta no encontrada, instrucción no reconocida, fallo al notificar o bucle infinito. El pipeline lo recoge y lo muestra como error de ejecución, sin romper la API.

## Ejemplo de traza

`SI luz_sala == ENCENDIDO ENTONCES APAGAR luz_sala`, con `luz_sala` en `APAGADO`:

| pc | Instrucción | flag | Efecto |
| --- | --- | --- | --- |
| 0 | `COMPARE luz_sala == ENCENDIDO` | `False` | `flag = (APAGADO == ENCENDIDO)` |
| 1 | `JUMP_IF_FALSE L1` | `False` | `pc` salta a `LABEL L1` (posición 3) |
| 2 | `SET_STATE luz_sala APAGADO` | `False` | No se ejecuta (saltada) |
| 3 | `LABEL L1` | `False` | No hace nada |
| 4 | `HALT` | `False` | Termina, `luz_sala` sigue en `APAGADO` |

Si `luz_sala` estuviera en `ENCENDIDO`, `flag` sería `True`, no se saltaría y `SET_STATE` la dejaría en `APAGADO`.

## Correo

Se envía por SMTP a Mailpit (`mailpit:1025` en Docker). Los correos se ven en http://localhost:8025.

## Evidencia

Salida de `python -m pytest tests/test_optimizador.py tests/test_vm.py -v` con todo integrado en `develop`:

```text
collected 15 items

tests/test_optimizador.py::test_elimina_redundante PASSED                      [  6%]
tests/test_optimizador.py::test_elimina_sobrescrita PASSED                     [ 13%]
tests/test_optimizador.py::test_no_elimina_si_hay_lectura_en_medio PASSED      [ 20%]
tests/test_optimizador.py::test_no_toca_efectos_externos PASSED                [ 26%]
tests/test_optimizador.py::test_no_cruza_etiquetas PASSED                      [ 33%]
tests/test_optimizador.py::test_reporta_cambios PASSED                         [ 40%]
tests/test_optimizador.py::test_optimizacion_conserva_el_resultado[ir0] PASSED [ 46%]
tests/test_optimizador.py::test_optimizacion_conserva_el_resultado[ir1] PASSED [ 53%]
tests/test_optimizador.py::test_optimizacion_conserva_el_resultado[ir2] PASSED [ 60%]
tests/test_vm.py::test_set_state PASSED                                        [ 66%]
tests/test_vm.py::test_get_state_produce_resultado PASSED                      [ 73%]
tests/test_vm.py::test_condicional_falso_salta PASSED                          [ 80%]
tests/test_vm.py::test_condicional_verdadero_ejecuta PASSED                    [ 86%]
tests/test_vm.py::test_notificar_y_correo PASSED                               [ 93%]
tests/test_vm.py::test_estado_invalido PASSED                                  [ 100%]

============================== 15 passed in 0.22s ==============================
```

### Evidencia en la interfaz web

Ejecución completa en la aplicación web mostrando el cambio de estado de los dispositivos, las notificaciones generadas y la salida de las etapas:

![Ejecución en la máquina virtual](img/ejecucion_vm.png)