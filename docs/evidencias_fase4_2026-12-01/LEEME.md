# Evidencias del 1-dic-2026 (fase 4)

- `telefono/sesiones_calibracion_1dic.txt`: patrones `F:` de las tres sesiones de calibración (en mano antes y después del ajuste, y montado en el casco) y de la OTA.
- `telefono/logcat_sidam.txt`: registro de la app desde la OTA.
- `telefono/registros/sidam-2026-12-01.txt`: bitácora en archivo de la app, desde las 21:41, con la salud `Q:` cada 5 s.
- `serie/ota_serie.txt`: la OTA vista desde la placa (recepción, validación, arranque en ota_1, confirmación).
- `serie/` (resto): diagnóstico de la falla intermitente del sensor con USB. Las pruebas A/B cubren el Bluetooth, la impresión CSV, el reinicio por serie y el cargador de la laptop; el sensor quedó sano en todas las condiciones finales.
- Resúmenes con tablas: `docs/13` (detector), `docs/14` (OTA), `docs/12` (costos mecánicos ≈383 MXN).
- Respaldo de los 2 MB de la placa antes de la OTA: `respaldos/` (fuera del repositorio).
