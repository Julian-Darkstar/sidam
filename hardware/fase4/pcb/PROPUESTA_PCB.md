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
