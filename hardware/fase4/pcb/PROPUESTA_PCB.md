# Propuesta de PCB portadora — 20 de noviembre de 2026

## Alcance

Proponemos una placa de una cara de cobre para reutilizar el ESP32-C3 SuperMini y el módulo IMU que ya tenemos. Esta entrega separa la distribución mecánica de la carcasa. No es todavía una PCB ruteada ni un archivo Gerber: faltan las medidas verificadas, las capacidades del fabricante y cerrar la alimentación con batería.

## Distribución nominal

- Contorno: 56 × 32 mm, espesor provisional de 1.6 mm y esquinas de radio 3 mm.
- Cuatro agujeros cerrados de 2.4 mm de diámetro, centros (±24, ±13) mm respecto del centro de la placa. Tornillería y holgura por confirmar.
- ESP32-C3 SuperMini en el lado izquierdo, acostado; envolvente supuesta de 18 × 22 mm.
- IMU en el lado derecho, acostada. Corregimos la representación según la fotografía: ocho terminales en un borde y dos agujeros en el opuesto. Envolvente provisional de 20 × 16 mm, paso nominal de terminales 2.54 mm, agujeros de módulo de 3 mm. Estas medidas no se deducen con precisión de la foto y deben medirse.
- Batería y cargador bajo la portadora, como en la propuesta anterior; no representamos aquí su circuito de alimentación como resuelto.
- Dejaremos zonas sin cobre bajo las cabezas de tornillos y la antena del ESP, según las medidas y los requisitos reales del módulo.

## Conexiones establecidas por el prototipo

| Terminal IMU | Conexión prevista | Evidencia / estado |
|---|---|---|
| VCC | 3V3 del ESP | Alimentación usada en el montaje funcional |
| GND | GND común | Montaje funcional |
| SCL | GPIO5 | `firmware/main/sidam.c` |
| SDA | GPIO4 | `firmware/main/sidam.c` |
| XDA, XCL | Sin conectar para esta adquisición I2C | Bus auxiliar no usado |
| AD0 | GND | Dirección utilizada 0x68 |
| INT | Pendiente de definir; no asignamos un GPIO por apariencia | Validar versión final de firmware |

La serigrafía del módulo dice MPU-6050; el registro WHO_AM_I del montaje respondió 0x70 y el firmware lo identificó como MPU6500. Conservamos esa distinción y no usamos una huella de otro módulo suponiendo equivalencia.

## Pendientes antes de fabricar

Confirmar dimensiones y posición de cada terminal; decidir montaje soldado o con conectores; definir pulsador físico y su GPIO; cerrar regulación, protección y corriente de carga de la batería; conocer anchos, separaciones, brocas y material del fabricante CNC. Después elaboraremos esquema eléctrico, huellas verificadas, pistas y revisión de conexiones. La imagen 3D no sustituye estas comprobaciones.

Modelo: `../cad/propuestas_separadas.py`, función `pcb_propuesta`. Imagen: `../render/pcb_propuesta_final.png`. Las revisiones digitales no encontraron volumen compartido entre las 43 piezas representadas; no validan conexiones, soldaduras, rigidez ni dimensiones reales.


## Revisión editable posterior: USB hacia la izquierda

La versión actual de distribución y conexiones está en `kicad10_usb_izq_bateria/` (compatible con KiCad 10) y su fuente en `kicad_usb_izq_bateria/`. Supera el alcance de la propuesta mecánica anterior: incluye pistas reales de una cara y conexiones por cable de batería y TP4056. La etapa de alimentación sigue pendiente, con J9/J10 abiertos externamente; no se confirma todavía si podremos omitir el elevador. Consultar el README de esa revisión para pinout, puente obligatorio J4 y pendientes. La revisión inicial se conserva para trazabilidad y no es la distribución actual.


## Revisión 3 actual: adaptación a CNC de 1.5/1.5 mm

El fabricante local, por comunicación del usuario, indicó 1.5 mm mínimos tanto para pista como para separación. Adaptamos el borrador en `kicad_cnc_1p5/`, con copia compatible en `kicad10_cnc_1p5/` y paquete `SIDAM_PCB_CNC_1p5_preliminar.zip`. Esta es la distribución actual: mantiene 56 × 32 mm y los cuatro agujeros, pero sustituye los headers por ojales para cables cortos. Las pistas son de 1.5 mm y la separación mínima medida entre conexiones distintas es 2 mm. GND y AD0 se unen por cobre; no se requiere el puente J4. La revisión 2 se conserva como antecedente y no cumple los nuevos límites CNC. Alimentación y montaje de módulos siguen pendientes; no se exportó Gerber ni se solicita fabricación.


## Revisión 4 actual: distribución por módulos y plantillas 1:1

El usuario pidió recuperar una distribución visual semejante a la revisión 2, con nombres de componentes y conexiones. La nueva revisión está en `kicad_distribucion_modulos/` y su copia compatible en `kicad10_distribucion_modulos/`. La PCB crece a 62 x 38 mm y utiliza esquinas R14 para conservar los soportes existentes de PCB y librar los postes de tapa de radio 3 mm. Mantiene el patrón de tornillos de 48 x 26 mm. La comprobación nominal en planta da una holgura de aproximadamente 0.69 mm a esos postes; no valida altura, tolerancias ni fijación de módulos.

Las pistas guardadas miden 1.5 mm; la separación mínima entre cobres de conexiones distintas es aproximadamente 1.99 mm, por encima del mínimo de 1.5 mm. Se verifican las dos copias con DRC sin errores ni advertencias y con lectura de geometría. Los módulos continúan conectados por cables: no se representa una fila de 2.54 mm como fabricable con esas reglas. Los nombres de ESP, sensor, TP4056, batería, interruptor, pulsador y elevador opcional aparecen en los planos.

La entrega actual es `SIDAM_revision4_PCB_y_plantillas.zip`; los PDF Carta/A4 en `../papel/revision4/` incluyen PCB real a escala 1:1, vistas de carcasa y maqueta para doblar. Se comprueban sus barras de 100 mm y se revisan visualmente las seis páginas. La alimentación y montaje real siguen pendientes y no se exportan Gerber.

## Revisión 5: cobre de una cara y programación fuera de la carcasa

El proyecto editable está en `kicad10_rev5/`. Los 24 puntos de soldadura conservan cobre solo en B.Cu. Los dos taladros reservados de J5 son mecánicos. El DRC de la revisión 5 dio cero infracciones y cero conexiones abiertas. La plantilla de revisión 4 conserva validez para el contorno y los cuatro centros de fijación. Para cobre, cableado y montaje se usa la documentación de la revisión 5.

El USB de la SuperMini apunta a la izquierda y se accede después de extraer la portadora. El mazo debe permitir la extracción desde arriba. El elevador sigue pendiente y el ajuste físico de la electrónica, los tornillos y el cableado se comprueba con las piezas reales.

## Revisión 6: nueva distribución según la imagen de referencia

El proyecto de esa revisión está en `kicad10_rev6/`. Recupera dos filas de conexiones del ESP a la izquierda, la hilera de la IMU a la derecha, la alimentación en la parte superior y las conexiones de batería abajo. J4 es un puente de alambre aislado obligatorio por la cara de componentes de esa revisión. Sus dos puntos se unen después del fresado para cerrar el retorno de GND de la IMU.

El trazado nuevo tiene pistas de 1.5 mm en B.Cu y separación mínima de 1.639 mm. KiCad reportó cero infracciones y cero conexiones de cobre abiertas. Las maquetas de papel Carta y A4 en `../papel/revision6/` muestran la PCB de 62 × 38 mm a escala 1:1. Conservan el contorno y fijaciones comprobados en planta con la carcasa existente.

## Revisión 7: nuevo diseño a partir del cableado del prototipo

La revisión activa está en `kicad10_rev7/`. Reorganiza el ruteo en bandas para el pulsador, el bus I²C y la alimentación. Incluye el AU-1013 por cable a GPIO3 y GND, y el BTS-09 de un polo en serie con OUT+ del TP4056. JP1 es el enlace desmontable a VIN. El esquema, el mapa de pines y la placa están en el mismo proyecto. La etapa regulada y el montaje físico siguen pendientes.

La placa de 62 × 38 mm conserva el patrón de fijación. Cobre solo en B.Cu, pistas de 1.5 mm y separación mínima de 1.75 mm. Las maquetas Carta y A4 actualizadas están en `../papel/revision7/`.
