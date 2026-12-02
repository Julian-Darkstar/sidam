# SIDAM REV7

Abrir `SIDAM_REV7.kicad_pro` en KiCad. El proyecto incluye el esquema de conexiones, la PCB, las bibliotecas locales y un mapa de soldadura. Cada referencia J corresponde a un grupo lógico de ojales para cable. Las posiciones no reproducen terminales de módulos comerciales. Usar los números de pad del CSV y leer las etiquetas del módulo físico al conectar.

## Diagrama base y señales verificadas

El apartado «Conexiones utilizadas» del informe SIDAM describe el cableado del prototipo. La REV7 conserva GPIO4 a SDA, GPIO5 a SCL, 3V3 a VCC y tierra común a GND y AD0. INT, XDA y XCL se dejan libres. El retorno de tierra de la IMU va por la pista de B.Cu.

[Informe SIDAM](https://docs.google.com/document/d/1VrFIIseQZHrPw1isYGquEYo4Gi6WPzpArz0Bq-Bs8J8/edit)

| Ref. | Equipo | Terminales por número |
|---|---|---|
| J1 | ESP32-C3 SuperMini | 1 GND, 2 3V3, 3 GPIO4, 4 GPIO5, 5 GPIO3, 6 VIN |
| J2 | MPU6500 en módulo GY-521 | 1 GND, 2 VCC, 3 SDA, 4 SCL, 5 AD0 |
| J3 | AU-1013, contacto momentáneo NA | 1 GPIO3, 2 GND |
| J4 | Batería de 400 mAh | 1 BAT+, 2 BAT− |
| J5 | Módulo TP4056 con terminales de salida separados | 1 B+, 2 B−, 3 OUT+, 4 OUT− |
| J6 | BTS-09, ON/OFF de un polo | 1 desde OUT+ del TP4056, 2 hacia IN+ del regulador |
| J7 | Etapa regulada externa de tierra común | 1 IN+, 2 IN−, 3 OUT+, 4 OUT− |
| JP1 | Enlace extraíble de servicio | 1 OUT+ regulado, 2 VIN del ESP |

GPIO3 es la asignación propuesta para la cancelación. El firmware deberá habilitar su pull-up, detectar nivel bajo y filtrar rebotes. El firmware actual carece de esa entrada física. El AU-1013 y el BTS-09 se conectan por dos cables cada uno y se montan en la carcasa. Hace falta medir cuerpo, terminales y recorrido de ambos antes de cortar la carcasa. La ficha pública del BTS-09 publica especificación CA. Confirmar capacidad en CC para la corriente e irrupción del regulador elegido antes del montaje definitivo.

[AU-1013](https://www.steren.com.mx/micro-switch-de-push-horizontal-con-2-terminales-chasis-y-vastago-mediano.html) · [BTS-09](https://www.steren.com.mx/switch-miniatura-de-balancin-de-1-polo-1-tiro-2-posiciones.html) · [GPIO ESP32-C3](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/gpio.html)

## Alimentación y servicio

La batería va a B+/B−. La carga usa la entrada USB del TP4056. OUT+ pasa por el BTS-09 hacia la etapa regulada externa. OUT− del TP4056 es tierra del sistema. B− se mantiene como red separada de OUT− en la portadora. Antes de cargar, identificar la variante del módulo y verificar la corriente programada de carga contra la ficha de la celda de 400 mAh. Durante la carga, el BTS-09 se deja en OFF. No se implementó reparto de carga.

La salida regulada prevista se fija una vez comprobada la entrada VIN de la SuperMini y la capacidad de la etapa bajo carga. Mantener JP1 abierto hasta verificar ambas. JP1 se implementa mediante un enlace desmontable por cable entre sus dos ojales. Para programar, apagar el BTS-09, desconectar la carga y batería, abrir JP1, retirar la portadora y conectar el USB de la SuperMini. Su USB apunta a la izquierda y se accede con la PCB extraída. Confirmar acceso al abrir y desconexión del mazo con las piezas montadas.

[Hoja de datos TP4056](https://toppwr.com/uploadfile/file/20240130/65b892bb04a3c.pdf)

## Geometría y comprobaciones

La PCB conserva el contorno nominal de 62 × 38 mm, esquinas R14 y cuatro taladros de fijación Ø2.4 mm, en un patrón de 48 × 26 mm. El contorno tiene 0.69 mm de holgura nominal en planta frente a los postes. Aún falta verificar las alturas de los componentes, el recorrido de extracción y la ubicación de la antena.

Los 27 pads de soldadura y las pistas están en B.Cu. F.Cu queda vacía. Ancho de pistas 1.50 mm y separación mínima 1.75 mm entre redes distintas. Los ojales tienen cobre de Ø3 mm y taladros de Ø1 mm para cable. El fresado se prevé sin metalizado. DRC, ERC del esquema de interfaces y correspondencia entre esquema y PCB dieron cero incidencias. La revisión es para prototipar el montaje. Quedan pendientes los ensayos físicos y la etapa de alimentación.
