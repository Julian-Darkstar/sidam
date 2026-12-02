# SIDAM - Revisión 4: distribución por módulos

Retomamos la organización de la referencia del usuario: ESP32-C3 SuperMini a la izquierda, sensor a la derecha, conexiones de alimentación agrupadas y cada pin rotulado. Es una PCB nativa editable, con contornos de módulos en Dwgs.User y agrupaciones de terminales en F.Fab. Esas líneas son referencias de colocación, no taladros ni recortes.

## Medidas y montaje

- PCB: **62 x 38 mm, esquinas R14**, espesor nominal 1.6 mm pendiente de material real.
- Carcasa existente: exterior nominal **70 x 45 x 22 mm**, interior en planta 66 x 41 mm con esquinas R6.
- Cuatro agujeros sin metalizar de 2.4 mm: centros (7,6), (55,6), (55,32), (7,32) mm, desde esquina superior izquierda de la PCB.
- La separación entre tornillos sigue siendo 48 x 26 mm: puntos relativos al centro (+/-24,+/-13), iguales a los soportes existentes.
- Las esquinas amplias permiten librar los postes independientes de tapa (radio 3 mm, centros +/-30,+/-17 respecto del centro de la carcasa). Holgura nominal medida en planta: aprox. **0.69 mm**. No equivale a una comprobación del montaje completo o tolerancias de impresión.

Para recuperar una distribución reconocible sin bajar los límites de fresado se amplió la PCB desde 56 x 32 mm. La esquina R14 evita interferir con los postes de tapa sin añadir muescas ni sustituir los agujeros propios de fijación. Las tarjetas de papel anteriores de 56 x 32 mm dejan de representar el contorno actual: usar las de `papel/revision4/`.

## Reglas CNC y conexiones

Pistas de 1.5 mm solo en B.Cu, sin vías ni puentes de alambre. El proyecto declara 1.5 mm mínimos tanto de pista como de separación. La separación mínima medida entre cobres de conexiones distintas es aprox. 1.99 mm. Ojales para cable: cobre circular de 3 mm, agujero de 1 mm. El tamaño nominal de punta de la fresa V (0.1 mm, 45 grados) no sustituye el diámetro indicado de los agujeros.

**Los módulos se conectan mediante cables cortos. No insertar las filas de 2.54 mm de los módulos en esta portadora.** La distancia entre los ojales no reproduce la separación física entre pines del ESP o del sensor. Se conservaron números de terminal de revisiones anteriores para rastrear las redes; seguir los nombres de señal y el mapa, no interpretar los números como un header continuo.

### Mapa de conexión

Coordenadas X,Y en mm. El CSV adjunto se extrae de la PCB guardada.

| Componente | Puntos de la portadora |
|---|---|
| ESP32-C3 SuperMini | GPIO5/SCL: J1.8 (8.5,10.5); GPIO4/SDA: J2.5 (14,10); 3V3: J2.6 (20,10); GND: J2.7 (26,10); pin 5V/VIN: J2.8 (12,4). Alimentación pendiente de validar. |
| Sensor MPU6500, módulo rotulado MPU6050/GY-521 | SCL: J3.3 (26,28); SDA: J3.4 (32,28); VCC: J3.1 (38,28); GND: J3.2 (44,28); AD0: J3.7 (50,28). GND y AD0 se unen por cobre. XDA, XCL e INT del módulo sin uso. |
| Batería 400 mAh | Positivo: J6.1 (12,28); negativo: J6.2 (18,28). |
| Cargador TP4056 - batería | B+: J7.1 (12,34); B-: J7.2 (18,34). |
| Cargador TP4056 - salida | OUT+: J8.1 (58,14); OUT-: J8.2 (58,20). B- y OUT- no se unen por cobre. |
| Elevador a 5 V, opcional y sin seleccionar | IN+: J9.1 (43,13), IN-: J9.2 (43,19); OUT+: J10.1 (37,13), OUT-: J10.2 (37,19). Mantener sin cableado externo hasta validar alimentación. |
| Interruptor de alimentación, dos polos | J11.1 (25,3) con J11.2 (31,3) y J11.3 (37,3) con J11.4 (43,3) en encendido; abrir ambos pares en apagado. No es una huella de interruptor comprado. |
| Pulsador de cancelación | Reserva J5.1 (5,16), J5.2 (5,22), aislada, sin GPIO asignado. No funciona todavía como cancelación física. |

## Alimentación y pendientes

El regulador de la SuperMini no se ha identificado. No se ha decidido comprar ni montar el elevador y no se ha validado el enlace sin elevador: **no puentear J9/J10 ni conectar batería directamente a 3V3**. Si se elige elevador, comprobar y ajustar la salida a 5 V antes de conectar el ESP. El nombre de red `PROTECTED_OUT_PLUS` no demuestra protección real del TP4056: faltan identificación de sus chips y ajuste de corriente de carga, además de la especificación de batería.

El interruptor se propone separado del pulsador. Programar o cargar con él apagado y un solo USB conectado a la vez; no existe selección automática de fuentes ni uso durante carga validado.

La distribución de los módulos es nominal y por cables. La sujeción de la portadora no asegura los módulos: se requieren fijación rígida del sensor, aislamiento, sujeción de batería y alivio de tensión de cables. La ventana de programación izquierda y la salida de carga todavía deben ajustarse en la carcasa. Hay cobre bajo contornos de módulos; la antena y sus distancias deben revisarse antes de fabricar. Los modelos 3D anteriores conservan una placa de volumen más antigua y no son una representación de fabricación de esta revisión.

## Comprobación de archivos y papel

Se incluyen `revision_DRC.json` y `revision_geometria_conexiones.json` para la PCB guardada de cada carpeta. Comprueban redes, anchos, separaciones, una cara de pistas, ausencia de vías, dimensiones, agujeros y holguras en planta con soportes. El informe registra SHA256 de la PCB. La copia compatible con KiCad 10 se comprueba por separado después de exportar, sin pérdida declarada por el conversor.

No existe esquema `.kicad_sch`: la fuente eléctrica explícita es `ESPECIFICACION_CIRCUITO.json` y `portadora.net`. No se afirma haber ejecutado ERC. Un DRC limpio no valida la electrónica con batería ni el montaje real.

Los PDF Carta y A4 en `papel/revision4/` tienen tres páginas: PCB con nombres y ajuste en planta; vistas de carcasa y tarjetas de componentes nominales; maqueta para doblar y tarjeta de PCB. Son vectores generados desde `geometria_impresion.json`, no una captura redimensionada. Imprimir a 100% y medir la barra de 100 mm antes de cortar. La maqueta no reproduce espesor ni resistencia, y el dibujo del clip solo muestra su volumen nominal, no un enganche funcional.

**Borrador para revisión de medidas. No se exportaron Gerber, no se solicita fabricación y no se modificaron firmware ni aplicación.**
