# SIDAM

## Trabajo actual en la rama fase-3

El incremento más reciente añade una [prueba integrada con datos sintéticos](docs/10_prueba_integrada_sintetica.md), diferenciada de lecturas físicas y del botón que inicia directamente una prealerta. Requiere firmware 05 y app 0.4; la evidencia nueva se registra después del ensayo en el Xiaomi.


Integramos la comunicación BLE, la app Android, la prealerta y su cancelación. El firmware actual añade un detector experimental que arranca desactivado y requiere estimación de sesgo en reposo. Sus rangos y tasa cambian a ±8 g, ±1000 grados/s y 100 Hz nominales. Consultar [detector y pruebas](docs/09_detector_experimental.md), [bitácora](docs/06_bitacora_fase3.md) y [app Android](android/README.md). Las pruebas físicas nuevas se documentan cuando se realizan; no afirmamos validación de accidentes ni llamadas. La etiqueta fase-2 conserva la entrega original.

## Antecedente de la entrega de fase 2

Los apartados siguientes conservan el resumen de esa entrega histórica. Sus rangos, tasas y estado de validación no sustituyen los del incremento actual.


Sistema Integrado de Detección de Accidentes para Cascos de Motocicleta. En esta entrega implementamos y probamos la adquisición inercial, el filtrado y la visualización. Las capturas se realizaron el 15 de octubre de 2026.

## Consulta rápida para evaluación

- [Índice de evidencias y relación con el informe](docs/04_indice_evidencias.md).
- [Código del firmware](firmware/main/sidam.c).
- [Conexión y ejecución](docs/01_puesta_en_marcha.md).
- [Plan de validación y pruebas pendientes](docs/02_validacion_fase2.md).
- [Bitácora experimental completa](evidencias/BITACORA.md).
- [Informe compartido](https://docs.google.com/document/d/1VrFIIseQZHrPw1isYGquEYo4Gi6WPzpArz0Bq-Bs8J8/edit). Su acceso depende de los permisos del documento; el código y las evidencias de este repositorio son públicos.

La etiqueta **fase-2** identifica la versión de entrega. El cronograma original situaba esta fase del 14 de septiembre al 9 de octubre; registramos la fecha real de las pruebas sin modificar ese antecedente.

## Montaje y alcance

Utilizamos una ESP32-C3 SuperMini y un módulo comercializado como MPU6050/GY-521, identificado por WHO_AM_I=0x70 como MPU6500. Conectamos 3V3→VCC, GND→GND, GPIO4→SDA, GPIO5→SCL y GND→AD0. Alimentamos por USB y usamos la dirección I2C 0x68.

Adquirimos seis ejes a 50 Hz nominales, convertimos a g y grados/s y aplicamos EMA con α=0.2. El CSV conserva tiempo, seis valores crudos, seis físicos y seis filtrados. Con `--continuo` capturamos hasta cerrar la ventana o pulsar Ctrl+C: guardamos todas las muestras válidas y mostramos las últimas 500 en la gráfica en vivo. Al abrir un CSV mostramos su historial completo.

## Resultados comprobados

| Evidencia | Resultado |
|---|---|
| Reposo, reposo_02.csv | 1497 muestras en 29.920 s; mediana y máximo de intervalo: 20 ms; sin huecos mayores de 40 ms |
| Magnitud en reposo | Mediana 1.02534 g |
| Filtro EMA | Reducción de desviación estándar de 18.710% a 74.186% según canal |
| Orientaciones | Identificamos ±X, ±Y y ±Z en las capturas; no equivale a calibración |
| Captura continua | 12797 muestras en 256.200 s; identificamos -X en un tramo de 16.580 s |

P01, P02, P03 y P05 cuentan con evidencia. P04 (giros controlados), P06 (60 s de estabilidad con revisión de errores) y P07 (arranque sin sensor) siguen pendientes en nuestro protocolo. Conservamos el sesgo del giroscopio, incluido Y≈1.93385 grados/s en reposo. No hemos validado detección de accidentes, BLE, batería ni montaje en casco.

## Ejecutar las herramientas

Desde la raíz del repositorio, con Python y acceso al puerto serial:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r herramientas/requirements.txt
python herramientas/analizar.py evidencias/reposo_02.csv
python herramientas/visualizar.py --archivo evidencias/reposo_02.csv
python herramientas/visualizar.py --puerto /dev/ttyACM0 --salida evidencias/nueva_captura.csv --continuo --imagen evidencias/nueva_captura.png
```

Usar un nombre nuevo para cada captura: no sobrescribimos los CSV existentes. Para compilar y cargar el firmware consultar la guía; utilizamos ESP-IDF v6.1-beta1 y destino esp32c3. Solo un programa puede utilizar el puerto a la vez.

## Contenido

- `firmware/`: proyecto ESP-IDF y configuración reproducible.
- `herramientas/`: captura, visualización y análisis.
- `docs/`: guía, protocolo e índice para evaluación.
- `evidencias/`: CSV, imágenes y bitácora; incluye intentos que no acreditaron -X.
- `informe/`: fotografías del montaje, recortes de compras y figuras derivadas.

Las imágenes guardadas durante captura en vivo pueden mostrar solo la ventana final de 500 muestras. Los CSV conservan la sesión completa; las figuras del informe se generaron a partir de esos archivos. El índice distingue capturas originales, extractos y figuras derivadas.

## Referencias técnicas

- [Espressif: I2C para ESP32-C3](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/i2c.html).
- [Espressif: ESP32-C3](https://documentation.espressif.com/esp32-c3_datasheet_en.html).
- [TDK: mapa de registros MPU6500](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6500-Register-Map2.pdf).

Este repositorio documenta un prototipo educativo de fase 2. No constituye un dispositivo de seguridad validado.

Ensayo físico suave: [procedimiento y parámetros](docs/11_ensayo_fisico_suave.md), firmware 06 y app 0.5.

## Entrega de fase 3

[Informe integrado](informe/fase3/SIDAM_Informe_Fases_2_y_3.docx) y [app Android 0.5](entregables/SIDAM-fase3-ensayo-fisico-0.5.apk). El APK es de pruebas, firmado para depuración y sin llamadas; funciona en primer plano. [Documento compartido](https://docs.google.com/document/d/1VrFIIseQZHrPw1isYGquEYo4Gi6WPzpArz0Bq-Bs8J8/edit). Las evidencias completas están en evidencias/fase3; los ensayos con datos ficticios y con sensor real se documentan por separado.
