# SIDAM · revisión 6 · distribución de la referencia

Abrir `SIDAM_portadora_preliminar.kicad_pro` en KiCad con su biblioteca incluida. `Vista_REV6.png` muestra la portadora desde la cara de componentes. Los rectángulos son guías de colocación. El dibujo usa los ojales eléctricos necesarios para conectar los módulos por cable corto. Sus dimensiones y taladros físicos se deben medir antes de definir su montaje.

- ESP32-C3 SuperMini a la izquierda. J2 arriba reúne VIN, GND, 3V3 y SDA. J1 abajo lleva SCL.
- MPU6500/GY-521 a la derecha. J3 reúne VCC, GND, SCL, SDA y AD0. XDA, XCL e INT del módulo quedan libres.
- J11 y J8 arriba para interruptor y salida TP4056, con J10/VIN y J9/IN debajo. J6/BAT y J7/B quedan en la parte inferior izquierda. J5 mantiene dos taladros de reserva mecánica, sin GPIO.
- **J4.1 y J4.2 deben unirse con un puente de alambre aislado por la cara de componentes.** El cable cruza por encima de las señales. J4.1 viene de GND de la IMU y J4.2 va a GND común y AD0. El DRC verifica las dos redes de cobre por separado. Después de montar el puente, comprobar continuidad entre el GND del ESP, GND de la IMU y AD0.

| Conexión | Puntos de la portadora |
|---|---|
| SDA, GPIO4 | J2.5 ↔ J3.4 |
| SCL, GPIO5 | J1.8 ↔ J3.3 |
| VCC de IMU, 3V3 | J2.6 ↔ J3.1 |
| Batería y TP4056 | J6.1/J6.2 batería. J7.1/J7.2 a B+/B−. J8.1/J8.2 a OUT+/OUT−. B− queda separado de OUT−. |
| Interruptor | J11 cierra 1–2 y 3–4 en ON. En apagado abre los dos pares. |
| Etapa de alimentación por definir | J9 es la entrada y J10 es la salida hacia VIN. Mantener sin cableado externo. |

## Encaje y CNC

La PCB mide 62 × 38 mm, con esquinas R14 y cuatro taladros de fijación Ø2.4 mm en un patrón de 48 × 26 mm. Conserva los 0.69 mm nominales de holgura en planta frente a los postes de tapa. El USB de la SuperMini mira a la izquierda. Para programar, apagar, desconectar la batería y el USB del cargador, abrir la tapa y retirar la portadora de sus tornillos. La pared izquierda queda cerrada. El recorrido de extracción con componentes, tornillos y cableado reales está pendiente.

Pistas de 1.50 mm. Separación mínima de 1.639 mm entre cobres de redes distintas. 26 pads en B.Cu, F.Cu vacía, cero vías. Soldar desde B.Cu. El taller debe ejecutar los orificios de esta portadora sin metalizado. El espesor nominal de 1.6 mm queda por comprobar con el material. El proyecto incluye comprobación DRC y mapa de puntos de soldadura. El puente J4, el ajuste real y la alimentación por batería requieren prueba física. La etapa de 5 V sigue pendiente.
