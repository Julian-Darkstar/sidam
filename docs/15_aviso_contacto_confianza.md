# Aviso al contacto de confianza: SMS con ubicación y llamada (app 1.0, 2-dic-2026)

## Comportamiento
- Si la prealerta **no se cancela** en 15 s:
  - la voz avisa;
  - a los 4,5 s se envía un SMS con un enlace de Google Maps (precisión en metros);
  - después se llama al contacto de confianza.
- **Nunca se marca al 911 de forma automática.** Los números de emergencia se rechazan al guardar el contacto. La pantalla de alerta tiene un botón para testigos que abre el marcador de emergencia con el 911 escrito, pero solo marca si una persona confirma.
- **Sin contacto, o con el aviso apagado (modo prueba):** la voz pide ayuda a quien esté cerca y se repite.
- La pantalla se enciende al detectar un posible accidente (wake lock y alerta sobre la pantalla de bloqueo).
- Si la alerta es de prueba (simulada o de ensayo), el SMS lleva el prefijo `[PRUEBA]`.

## Prueba con el equipo (2-dic, 12:22–12:28)

| Hora (teléfono) | Evento (bitácora de la app) |
|---|---|
| 12:22:54 | Contacto de confianza guardado |
| 12:23:40 | SMS de prueba enviado (recibido por el contacto) |
| 12:24:44.6 | Prealerta simulada (`SIM`) |
| 12:24:59.7 | Venció el plazo de 15 s: alerta activa |
| 12:25:04.4 | SMS con ubicación enviado y llamada iniciada (4,7 s después, tras el aviso de voz) |
| 12:25:44 | Alerta finalizada (`RESET:1`) |

Resultado: el SMS llegó con la ubicación correcta (±42 m) y la llamada entró. Según el equipo, el SMS tardó en llegar por la red de telefonía; la app lo envió a tiempo, a las 12:25:04. Evidencias: `evidencias/fase4/capturas_app/2026-12-02_15` a `_23`, y la bitácora `docs/evidencias_fase4_2026-12-02_moto/telefono/registros/sidam-2026-12-02.txt`.
