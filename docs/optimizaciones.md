# Optimizaciones

> **Responsable:** Uriel Espinoza de la Rosa (`Uriel-tech302`)  
> **Número de control:** 22161681

## 1. Eliminación de instrucciones redundantes

```text
SET_STATE luz_sala ENCENDIDO
SET_STATE luz_sala ENCENDIDO   →   SET_STATE luz_sala ENCENDIDO
```

**Por qué conserva el comportamiento:** `SET_STATE` es idempotente: asignar el mismo estado dos veces deja el dispositivo en el mismo estado que asignarlo una sola vez. No hay lectura ni efecto entre las dos, así que la segunda no cambia nada observable. Se elimina la segunda y se reporta como `(redundante)`.

## 2. Eliminación de asignaciones sobrescritas

```text
SET_STATE luz_sala ENCENDIDO   →   SET_STATE luz_sala APAGADO
SET_STATE luz_sala APAGADO
```

**Por qué conserva el comportamiento:** la primera asignación nunca llega a observarse: antes de que nada la lea, la segunda asignación pone otro estado en el mismo dispositivo. El estado final es el de la segunda, con o sin la primera. Se elimina la primera y se reporta como `(sobrescrita)`. Solo es válida si entre las dos no hay una lectura (`GET_STATE`, `COMPARE`, `LIST`) ni un efecto externo (`NOTIFY`, `SEND_EMAIL`), porque esas instrucciones sí podrían observar el estado intermedio.

## Restricciones

- No se cruzan `GET_STATE`, `COMPARE`, `LIST` (leen el estado intermedio).
- No se eliminan ni reordenan `NOTIFY` ni `SEND_EMAIL`.
- Se trabaja por bloques básicos: nunca a través de `LABEL` o `JUMP_IF_FALSE`.
- El optimizador no modifica la lista original: devuelve una lista nueva y la lista de cambios, con la línea y el motivo de cada eliminación.

## Evidencia

Salida de `python -m pytest tests/test_optimizador.py tests/test_vm.py -v` con todo integrado en `develop` (9 pruebas del optimizador + 6 de la máquina virtual, incluidas las 3 de equivalencia semántica):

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
tests/test_vm.py::test_estado_invalido PASSED                                  [100%]

============================== 15 passed in 0.22s ==============================
```

### Evidencia en la interfaz web

Prueba ejecutada con el botón **Solo analizar** enviando `ENCENDER luz_sala` dos veces seguidas, donde el optimizador elimina la instrucción redundante y reporta el cambio:

![IR optimizado eliminando instrucción redundante](img/ir_optimizado.png)