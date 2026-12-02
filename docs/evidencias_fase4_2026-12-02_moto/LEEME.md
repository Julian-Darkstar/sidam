# Evidencias del recorrido en moto (2-dic-2026)

- `telefono/registros/sidam-2026-12-02.txt`: bitácora de la app (patrones, prealerta, voz, salud cada 5 s). El recorrido va de 08:59 a 09:25, hora del teléfono.
- `telefono/registros/sidam-2026-12-01.txt`: bitácora del día anterior, desde las 21:41.
- `telefono/logcat_sidam.txt`: registro de Android.
- Videos de la GoPro: `/home/darkstar/Vídeos/SIDAM` (GX01–GX03 en HEVC 1080p, 27,4 min; GL01–GL02 son las copias de baja resolución). El reloj de la GoPro no coincide con el del teléfono: hay que sincronizarlos con la pantalla del teléfono filmada al inicio.
- Análisis y tabla: `docs/13`, sección "Recorrido en moto".
- `gopro/telemetria_gopro.csv`: telemetría GPMF de la GoPro (ACCL y GYRO a 200 Hz, GPS5 a 18 Hz). Contiene coordenadas GPS, así que **no se publica**.
- `gopro/sincronizacion.txt`: el video empieza a las 08:58:07.8 (hora local, según el GPSU); t_video = hora_teléfono − 32287,8 s.
- Videos generados en `/home/darkstar/Vídeos/SIDAM`:
  - `SIDAM_recorrido_moto_2026-12-02.mp4`: los 3 capítulos unidos sin recomprimir (HEVC).
  - `SIDAM_recorrido_moto_telemetria_2026-12-02.mp4`: H.264 con el panel de telemetría y los eventos de SIDAM. La falsa alarma está en ≈14:23.
