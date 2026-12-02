# SIDAM · revisión 2 · USB a la izquierda

PCB preliminar de 56 × 32 mm, espesor nominal 1.6 mm, una cara de pistas (B.Cu), sin vías. Conservamos cuatro agujeros de 2.4 mm para atornillarla. Es una propuesta editable, no una autorización para fabricar ni un circuito con batería ensayado.

La vista 2D se observa desde los componentes, sin espejar. Los rectángulos grises indican posiciones nominales de módulos; no son recortes ni componentes instalados. El USB del ESP apunta hacia la izquierda. La carcasa necesitará una ventana suficientemente amplia para introducir el cuerpo del cable: el conector no está validado a ras de su pared.

## Qué se conecta

| Referencia | Función y terminales |
|---|---|
| J1 / J2 | Filas del ESP32-C3 SuperMini, girado 180° respecto de la primera propuesta. J2.8 = pin rotulado 5V/VIN, J2.7 = GND, J2.6 = 3V3; J2.5 = GPIO4 y J1.8 = GPIO5. |
| J3 | Sensor real de ocho terminales: 1 VCC, 2 GND, 3 SCL, 4 SDA, 5 XDA, 6 XCL, 7 AD0, 8 INT. XDA, XCL e INT quedan sin conexión. |
| J4 | **Puente obligatorio de alambre de 12.7 mm**, por la cara de componentes. Une la tierra de la IMU con la tierra del sistema y AD0. Sin este alambre, la IMU queda sin retorno de alimentación. |
| J5 | Reserva aislada para pulsador. Todavía no se asigna GPIO ni funciona como cancelación física. |
| J6 | Batería: 1 positivo, 2 negativo. |
| J7 | Cables hacia el TP4056: 1 B+, 2 B−. J6 y J7 unen solamente los terminales de batería. |
| J8 | Cables desde el TP4056: 1 OUT+, 2 OUT−. **B− y OUT− no se unen por cobre en esta PCB.** |
| J9 | Entrada de la etapa de alimentación pendiente: 1 positivo conmutado, 2 GND. |
| J10 | Salida de esa etapa: 1 hacia el pin 5V/VIN del ESP a través del interruptor, 2 GND. El nombre del pin del ESP no significa que aquí siempre haya 5 V. |
| J11 | Cuatro cables hacia un interruptor de dos polos, separado del pulsador: en encendido une 1–2 y 3–4; en apagado abre ambos pares. Es una conexión por cables, no la huella de un interruptor comprado. |

Los módulos TP4056 y la eventual etapa de alimentación se conectan por cable; sus dimensiones y agujeros no se inventaron como huellas. El conectorado propuesto ocupa espacio y no debe considerarse todavía el montaje compacto definitivo.

## ¿Se puede omitir el elevador?

**Pendiente de verificar la SuperMini real. No hace falta comprarlo todavía.** No identificamos su regulador a partir de las fotografías disponibles. Un esquema de otra SuperMini no demuestra que la nuestra sea idéntica.

La alternativa económica sería aprovechar el regulador que ya trae la placa y alimentar su entrada 5V/VIN desde la salida del TP4056. Antes se necesitan el modelo de regulador, su esquema de entrada/USB y una prueba de alimentación con la batería descargándose y Bluetooth activo. Si pierde regulación, puede haber reinicios antes de agotar la batería; no se ha medido autonomía ni fijado un umbral de apagado.

Mientras tanto, **J9 y J10 quedan sin cableado externo**. Si se valida la alternativa sin elevador, se documentará el enlace externo entre ambos; si se requiere uno, se conectará y ajustará su salida antes de alimentar el ESP. No se instalan puentes de alimentación a ciegas ni se conecta la batería al pin 3V3.

El ESP32-C3 requiere alimentación dentro de su rango admitido; las [guías oficiales de Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html) indican 3.0–3.6 V para sus líneas de alimentación y recomiendan una fuente capaz de entregar al menos 500 mA. Esas cifras pertenecen al chip, **no especifican el rango de entrada de nuestra SuperMini**. El TP4056 no convierte por sí solo la batería en una fuente regulada para el sistema.

## Carga y programación previstas

Este borrador utiliza desconexión manual, sin selección automática de fuentes ni reparto de carga. Para programar por el USB del ESP: interruptor apagado y USB del cargador desconectado. Para cargar: interruptor apagado y USB del ESP desconectado. No conectar ambos USB simultáneamente; sus tierras externas podrían unir B− con OUT− y eludir la protección de algunos módulos.

Falta comprobar la protección real del TP4056, el ajuste de corriente de carga y lo que admite la batería de 400 mAh. Tener B y OUT separados no confirma por sí solo su protección. No se ha autorizado todavía una conexión práctica con batería.

## Comprobaciones y pendientes

Los informes `revision_DRC.json` y `revision_conexiones.json` corresponden al archivo guardado de esta carpeta. Revisan conexiones, pistas de una cara, dimensiones y agujeros. La unión física de J4 se declara explícitamente como alambre: no se disimula con otra capa de cobre. No hay esquema `.kicad_sch`; la fuente explícita del borrador es `ESPECIFICACION_CIRCUITO.json` y `portadora.net`, sin afirmar que ejecutamos ERC.

Reglas provisionales: separación 0.25 mm, señales de 0.5 mm, alimentación/retorno de 0.8 mm, cobre al borde de 0.5 mm. Faltan los límites del taller CNC, medidas y pinout físicos, regulación, botón, alturas de montaje y zona libre de antena. El rectángulo de antena es solo una referencia pendiente: todavía hay pistas próximas/debajo de esa región y se revisará antes de fabricar. El DRC geométrico no valida radiofrecuencia, carga de batería ni comportamiento eléctrico real.

Se conserva la revisión 1 por separado. La carpeta fuente contiene `actualizar_usb_y_bateria.py` para regenerar la revisión de desarrollo; `helpers_pcb.py` solo aporta funciones auxiliares. La copia KiCad 10 se exporta y comprueba después; no se regenera directamente con ese script. Las huellas locales provienen de KiCad y se distribuyen con su licencia. No se exportaron Gerber de esta revisión.
