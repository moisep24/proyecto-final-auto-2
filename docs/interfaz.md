# Interfaz web

> Responsable: Carlosprogramacion12

## Secciones principales

1. **Panel de dispositivos:** muestra los 5 dispositivos simulados (`luz_sala`, `luz_cocina`, `ventilador1`, `alarma1`, `puerta_principal`) con indicador visual encendido/apagado y botón para reiniciar estados.
2. **Consola de instrucciones:** editor con numeración de líneas, resaltado automático de líneas con error, selector de ejemplos rápidos y botones **Ejecutar** (`Ctrl+Enter`), **Solo analizar** y **Limpiar**.
3. **Etapas del compilador:** muestra en paralelo los **Tokens**, el **AST** en formato de árbol colapsable, el **IR** y el **IR optimizado** (junto con el registro de optimizaciones aplicadas).
4. **Historial y notificaciones:** lista las ejecuciones guardadas en SQLite (haciendo clic en un comando se recarga en la consola) y las notificaciones generadas por `NOTIFICAR`.
5. **Acceso a Mailpit:** enlace directo en la barra superior a `http://localhost:8025` para revisar los correos enviados por SMTP.

## Comunicación con la API

La interfaz está hecha en HTML, CSS y JavaScript puro (`app/static/`) sin paso de compilación y consume la API de FastAPI mediante `fetch`:

| Acción | Método y ruta | Uso en la interfaz |
| :--- | :--- | :--- |
| Ejecutar / Analizar | `POST /api/ejecutar` | Envía `{ "codigo": "...", "ejecutar": true/false }` y pinta tokens, AST, IR, errores, resultados y dispositivos actualizados. |
| Consultar dispositivos | `GET /api/dispositivos` | Carga el estado inicial de los 5 dispositivos al abrir la página o reiniciar. |
| Consultar historial | `GET /api/historial` | Actualiza el panel de historial tras cada ejecución. |
| Consultar notificaciones | `GET /api/notificaciones` | Actualiza el panel de notificaciones tras cada ejecución. |
| Reiniciar estados | `POST /api/reiniciar` | Restaura los dispositivos a su estado inicial en SQLite. |

## Verificación en Docker

Se comprobó el arranque completo con `docker compose up --build`:
- Aplicación y API disponibles en `http://localhost:8000` y `http://localhost:8000/docs`.
- Bandeja SMTP de pruebas (Mailpit) disponible en `http://localhost:8025`.