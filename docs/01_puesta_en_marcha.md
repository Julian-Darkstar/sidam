# Conexión y ejecución

Guía histórica de la fase 2. Para el firmware actual de la rama fase-3, consultar [detector experimental](09_detector_experimental.md), donde se explican los rangos, la frecuencia y los nuevos controles. Las conexiones físicas se mantienen.

## 1. Identificar y conectar

Usar la ESP32-C3 SuperMini y un módulo MPU6050 con sus pines identificados. Los GPIO propuestos son 4 y 5, modificables en `firmware/main/sidam.c`. Comprobar las etiquetas y el esquema de la versión física de la placa: SuperMini no identifica un único fabricante.

Con USB desconectado:

| ESP32-C3 SuperMini | Módulo MPU6050 | Función |
|---|---|---|
| 3V3 | VCC del módulo compatible con alimentación 3.3 V | Alimentación |
| GND | GND | Tierra común |
| GPIO4 | SDA | Datos I2C |
| GPIO5 | SCL | Reloj I2C |
| GND | AD0 | Dirección 0x68 |

AD0 alto selecciona 0x69; el firmware prueba ambas direcciones. INT, XDA y XCL no se requieren. Confirmar que el módulo admite alimentar VCC a 3.3 V; si usa un regulador que impide esa operación, consultar su esquema antes de cambiar alimentación. Las líneas SDA/SCL deben tener pull-ups a 3.3 V, nunca a 5 V. Revisar primero las resistencias ya presentes en el módulo; si no existen, instalar pull-ups externas (por ejemplo 4.7 kΩ). Las internas del ESP32 se habilitan como apoyo, pero no sustituyen un bus correctamente polarizado.

Para esta etapa alimentar por USB; batería y cargador se integrarán después. GPIO18/19 corresponden al USB del C3 y GPIO2/8/9 son de arranque; no se usan aquí. No copiar GPIO22 de otras placas ESP32.

## 2. Compilar y cargar

Abrir una terminal ESP-IDF o activar la instalación local:

```bash
# Activar primero la instalación propia de ESP-IDF v6.1-beta1
cd firmware
idf.py set-target esp32c3
idf.py build
idf.py -p /dev/ttyACM0 flash monitor
```

Sustituir el puerto por el real. Esta instalación es ESP-IDF 6.1 beta1. `sdkconfig.defaults` propone consola USB Serial/JTAG y tick de 1 ms. Si el USB de una variante de placa usa un puente UART, ajustar consola en `idf.py menuconfig`. No se debe conectar un monitor y la herramienta Python simultáneamente al mismo puerto. Salir del monitor con Ctrl+].

Si no entra al cargador, mantener BOOT, pulsar y soltar RESET, y soltar BOOT; comprobar los botones de su placa. Si hay error de permisos del puerto, resolver acceso del usuario al dispositivo antes de intentar cargar.

## 3. Capturar y graficar

Desde `sidam/`, crear un entorno de Python e instalar dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r herramientas/requirements.txt
python herramientas/visualizar.py --puerto /dev/ttyACM0 --salida evidencias/nuevo_reposo.csv --segundos 30 --imagen evidencias/nuevo_reposo.png
```

Captura a 115200 para puentes UART (en USB nativo la tasa no fija el ritmo de muestreo). Ignora mensajes de arranque y filas no numéricas. El CSV conserva todas las muestras; la gráfica en vivo muestra las últimas 500. No sobrescribe un CSV existente. Cada repetición necesita un nombre nuevo. La duración se mide en la computadora; `t_ms` es tiempo de arranque del microcontrolador. El cierre de la gráfica termina la captura.

Para capturar sin interfaz gráfica y visualizar el CSV después:

```bash
python herramientas/visualizar.py --puerto /dev/ttyACM0 --salida evidencias/nuevo_reposo_sin_grafica.csv --segundos 30 --sin-grafica
python herramientas/visualizar.py --archivo evidencias/nuevo_reposo_sin_grafica.csv --imagen evidencias/nuevo_reposo_sin_grafica.png
```

## 4. Qué hace el firmware

- I2C a 100 kHz; verifica `WHO_AM_I` (0x75): 0x68 para MPU6050 o 0x70 para MPU6500, independientemente de la dirección del bus.
- Reinicia y despierta la IMU. Configura DLPF=3 (en MPU6500 también ACCEL_CONFIG2=3), divisor=19, aceleración ±2 g y giro ±250 grados/s. Lee de vuelta la configuración para detectar fallos.
- Tasa nominal de sensor: 50 Hz; tarea de lectura cada 20 ms. Sondeo DATA_RDY evita publicar muestras repetidas. No hay FIFO: una tarea retrasada puede perder muestras; medir el ritmo real con `t_ms`.
- Lee los registros 0x3B a 0x48 en una transacción, omite temperatura y convierte palabras big-endian con signo.
- Convierte aceleración a g dividiendo por 16384 y giro a grados/s dividiendo por 131.
- Aplica `y[n] = 0.2*x[n] + 0.8*y[n-1]` a cada eje; inicializa con la primera muestra. Ante error omite esa lectura y reinicia el filtro con la siguiente lectura válida. Tras fallo de inicialización se requiere corregir conexión y reiniciar.

La salida tiene 19 columnas: tiempo, seis enteros crudos, seis valores físicos sin EMA y seis filtrados. La curva «Sin filtro» ya pasa por el DLPF interno. La gravedad permanece en el acelerómetro; en reposo su vector tiene magnitud aproximada de 1 g. El giroscopio mide velocidad angular, no ángulos. No se ha realizado calibración de sesgos.

El rango ±2 g facilita demostrar movimientos suaves, pero se satura en impactos fuertes. La EMA atenúa y retrasa picos (retardo aproximado de baja frecuencia de 80 ms a 50 Hz). Antes de detectar accidentes hay que revisar rango, frecuencia, retardo y ruta de datos; esta configuración no es una validación de detección.

## Diagnóstico de ESP_ERR_INVALID_RESPONSE

Este mensaje no basta para atribuir la falla al cableado: puede indicar identidad inesperada o configuración leída distinta de la escrita. El firmware imprime ahora SDA/SCL, dirección, WHO_AM_I y, si falla la verificación, registro y valores esperado/recibido. Conservar el log completo desde RESET.

Las etiquetas SDA=8/SCL=9 de algunos diagramas de SuperMini no corresponden a este firmware: aquí se configura SDA=4/SCL=5. En el módulo fotografiado el orden impreso es VCC, GND, SCL, SDA, XDA, XCL, AD0, INT. Verificar cada cable por su etiqueta, no por su posición o color. Conectar AD0 a GND para fijar 0x68.


### Módulo identificado como MPU6500

En nuestro registro de arranque, el dispositivo respondió en dirección I2C 0x68 con WHO_AM_I=0x70. Esta identidad corresponde al MPU6500 según el [mapa de registros de TDK](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6500-Register-Map2.pdf), aunque la serigrafía del módulo diga MPU6050. La identidad por sí sola no certifica autenticidad ni funcionamiento completo.

El firmware reconoce explícitamente 0x68 (MPU6050) y 0x70 (MPU6500), rechaza otros valores y configura el filtro independiente de aceleración en 0x1D únicamente en MPU6500. Se conservan las escalas ±2 g y ±250 grados/s, la salida CSV y el alcance de fase 2. Verificamos reposo y movimientos en las capturas incluidas; consultar la bitácora para los estados de cada prueba.

El aviso de flash física de 4 MB frente a imagen de 2 MB es independiente de este rechazo de identidad. No impidió arrancar la aplicación; no es necesario cambiar particiones para corregir esta falla.

## Captura continua hasta cierre manual

Para corregir la orientación sin límite de tiempo:

```bash
python herramientas/visualizar.py --puerto /dev/ttyACM0 --salida evidencias/nueva_orientacion_continua.csv --continuo --imagen evidencias/nueva_orientacion_continua.png
```

Cerrar la ventana o pulsar Ctrl+C termina la captura, cierra el puerto y guarda el CSV y el PNG. La ventana no vuelve a abrirse al terminar. El CSV conserva todas las muestras y la gráfica solo las últimas 500. Usar un nombre nuevo en cada sesión. `--continuo` y `--segundos` son excluyentes; sin ninguno se conserva el límite anterior de 60 s. Con `--sin-grafica`, terminar mediante Ctrl+C.
