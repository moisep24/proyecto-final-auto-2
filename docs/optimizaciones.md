# Optimizaciones

> Responsable: Uriel-tech302

## 1. Eliminación de instrucciones redundantes

```
SET_STATE luz_sala ENCENDIDO
SET_STATE luz_sala ENCENDIDO   →   SET_STATE luz_sala ENCENDIDO
```

**Por qué conserva el comportamiento:** `SET_STATE` es idempotente: asignar el mismo estado dos veces deja el dispositivo en el mismo estado que asignarlo una sola vez. No hay lectura ni efecto entre las dos, así que la segunda no cambia nada observable. Se elimina la segunda y se reporta como `(redundante)`.

## 2. Eliminación de asignaciones sobrescritas

```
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

`pytest tests/test_optimizador.py -v` en la rama `feature/uriel-optimizador`:

```
6 passed, 3 xfailed
```

Las 6 pruebas propias del optimizador pasan. Las 3 de `test_optimizacion_conserva_el_resultado` quedan en `xfail` en esa rama porque usan la máquina virtual, que todavía no está en `develop` (está en `feature/uriel-vm`, pendiente de merge). Con la VM presente, esas 3 también pasan y el IR original y el optimizado dejan los mismos estados finales y los mismos efectos.
