# SIDAM · revisión 5 · portadora CNC de una cara

Abrir `SIDAM_portadora_preliminar.kicad_pro` en KiCad con la biblioteca incluida. Es una revisión editable para comprobar el montaje.

## Cambios respecto de la imagen y la revisión 4

La imagen corresponde a la revisión 2. Las filas de paso 2.54 mm y pads de 1.7 mm dejaban 0.84 mm libres. Se conserva la distribución general con ESP a la izquierda, IMU a la derecha y alimentación agrupada. Los módulos se cablean a puntos de soldadura de 3 mm, con taladro de 1 mm, sin insertar las filas de pines comerciales.

La revisión 4 llevaba pistas solo en B.Cu, pero sus pads tenían cobre en ambas caras. En la revisión 5 los pads retienen cobre solo en capas eléctricamente conectadas. F.Cu se verificó vacía en el trazado de KiCad. B.Cu conserva 24 pads conectados, 20 tramos de 1.5 mm y aproximadamente 1.99 mm de separación mínima entre cobres de redes distintas. El DRC dio cero infracciones y cero conexiones abiertas. Los dos taladros de J5 quedan exclusivamente como reserva mecánica. Los taladros de los puntos de soldadura se ejecutarán sin metalizar en el proceso CNC y la soldadura se hace desde la cara de cobre.

## Cableado comprobado en el archivo

| Señal | Origen | Destino |
|---|---|---|
| SDA | ESP GPIO4, J2.5 | IMU SDA, J3.4 |
| SCL | ESP GPIO5, J1.8 | IMU SCL, J3.3 |
| 3V3 | ESP 3V3, J2.6 | IMU VCC, J3.1 |
| GND | ESP GND, J2.7 | IMU GND, J3.2 y AD0, J3.7. Unión por cobre, sin puente J4. |
| Batería | J6.1 positivo, J6.2 negativo | TP4056 B+ y B−, J7.1 y J7.2 |
| Salida del TP4056 | OUT+ y OUT−, J8.1 y J8.2 | Interruptor J11.4 y GND del sistema, respectivamente |

La dirección I²C esperada con AD0 a GND es 0x68. El prototipo registró WHO_AM_I 0x70. XDA, XCL e INT quedan sin cablear. Las coordenadas y polaridades están en `MAPA_PUNTOS_SOLDADURA.csv`; comprobar el pinout con la serigrafía de las piezas físicas antes de soldar.

B− y OUT− son redes distintas en la portadora. J11 requiere dos contactos que cierren 1–2 y 3–4 al encender y abran ambos pares al apagar. J9 es la entrada de la etapa de alimentación pendiente y J10 es su salida hacia el pin 5V/VIN del ESP a través de J11. Mantener J9 y J10 con su cableado externo abierto hasta definir y probar la etapa. Verificar el valor de RPROG y la corriente de carga admitida por la celda de 400 mAh. El regulador y el circuito USB de la SuperMini concreta siguen por identificar.

## Montaje y programación

Contorno nominal de la portadora de 62 × 38 mm, R14 y espesor provisional de 1.6 mm. Las cuatro fijaciones de Ø2.4 mm están en (7,6), (55,6), (55,32), (7,32) mm desde la esquina superior izquierda. Coinciden en planta con el patrón CAD de 48 × 26 mm. El contorno tiene una holgura nominal de 0.69 mm a los postes de tapa. El modelo de carcasa aún muestra una portadora de volumen de 56 × 32 mm. La comparación de la revisión 5 se hizo con los postes y el interior de la carcasa, en planta.

La carcasa mantiene cerrada su pared izquierda. El USB de la SuperMini mira a la izquierda y se utiliza con la portadora fuera de la caja. La abertura derecha del CAD corresponde al cargador. Para programar, apagar, desconectar el USB del cargador y aislar la batería, abrir la tapa, retirar los cuatro tornillos de la portadora y extraerla antes de insertar el cable USB. El mazo de los elementos que queden sujetos a la caja debe poder desconectarse desde arriba o permitir la extracción sin tracción sobre las soldaduras. Verificar ese recorrido con los módulos, batería, enchufe, tornillos y mazo reales. Evitar que los cables queden atrapados al cerrar.

La IMU debe quedar rígida respecto de la portadora. Faltan por medir alturas y fijaciones reales de los módulos, holgura de tornillería, volumen de los cables y posición de la antena de la SuperMini. El tamaño se conserva como base nominal de revisión y todavía no se acredita como el mínimo posible.

`Vista_REV5.svg` es una vista de lectura desde componentes. `revision_DRC.json` y `revision_geometria_conexiones.json` documentan las comprobaciones digitales. El repositorio carece de esquema KiCad para ERC. La batería y el montaje completo siguen pendientes de prueba física. La entrega no incluye archivos para fabricación.
