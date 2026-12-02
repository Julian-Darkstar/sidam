# SIDAM — revisión 3 para CNC local, 1.5/1.5 mm

Borrador real de PCB en KiCad, de 56 × 32 mm, con pistas únicamente en B.Cu y cuatro agujeros sin metalizar de 2.4 mm en los centros (4,3), (52,3), (52,29), (4,29) mm. Conservamos el contorno y las fijaciones de la revisión 2. El espesor de 1.6 mm es nominal, no una medida confirmada del material del taller.

Esta revisión adapta las reglas a lo confirmado por el usuario el 20 de noviembre de 2026: mínimo **1.5 mm de pista y 1.5 mm entre cobres**. No se reutilizan las filas de terminales de 2.54 mm porque sus pads no admiten esa separación. Los módulos existentes se conectan por **cables cortos soldados**, sin comprar módulos diferentes ni conectores especiales. Los puntos de soldadura tienen cobre circular de 3 mm, taladro de 1 mm y al menos 5 mm entre centros.

Los rótulos de la imagen son ayudas de montaje y no significan que el fresado incluya serigrafía. La vista muestra el cobre desde arriba, sin espejar. En KiCad se puede activar Dwgs.User para ver la referencia nominal del ESP a la izquierda y del sensor a la derecha; esos rectángulos no son recortes ni una fijación mecánica verificada. El USB del ESP se conserva previsto hacia la izquierda, sujeto a comprobar espacio para el conector y el cuerpo del cable en la carcasa.

## Cambios respecto de la revisión 2

- Todas las pistas pasan a 1.5 mm y las reglas globales y de clase de red a 1.5 mm de separación.
- El cobre se distribuye en conexiones rectas, sin vías ni pistas en la cara superior.
- Se cambian las huellas de headers por ojales de soldadura separados; **ya no se pueden insertar directamente las filas del ESP ni de la IMU**.
- Tierra y AD0 de la IMU quedan unidos por cobre. Se elimina J4 y su puente de alambre obligatorio.
- Conservamos batería, B+/B−, OUT+/OUT−, interfaz de etapa opcional e interruptor externo. B− sigue separado de OUT− en la portadora.
- El pulsador continúa como reserva aislada; no se inventó una función física que todavía no hemos implementado.

## Mapa de soldadura

Coordenadas en mm, con origen en la esquina superior izquierda. Los números de terminal se conservan para rastrear conexiones anteriores: no representan una fila comercial. El archivo `MAPA_PUNTOS_SOLDADURA.csv` enumera los 26 puntos leídos de la PCB guardada.

| Punto | Posición X, Y | Cable hacia |
|---|---|---|
| J2.6 | 9, 8 | 3V3 del ESP |
| J2.7 | 9, 13 | GND del ESP |
| J1.8 | 9, 18 | GPIO5 del ESP, reloj SCL |
| J2.5 | 9, 23 | GPIO4 del ESP, datos SDA |
| J2.8 | 9, 28 | Pin rotulado 5V/VIN del ESP; alimentación pendiente de validar |
| J3.1 | 27, 8 | VCC del sensor |
| J3.2 | 27, 13 | GND del sensor |
| J3.3 | 27, 18 | SCL del sensor |
| J3.4 | 27, 23 | SDA del sensor |
| J3.7 | 32, 13 | AD0 del sensor, conectado a GND por cobre |
| J5.1 / J5.2 | 4, 18 / 4, 23 | Reserva aislada, sin GPIO |
| J6.1 / J6.2 | 37, 3 / 37, 8 | Positivo / negativo de batería |
| J7.1 / J7.2 | 47, 3 / 47, 8 | B+ / B− del TP4056 |
| J8.1 / J8.2 | 47, 18 / 47, 13 | OUT+ / OUT− del TP4056 |
| J9.1 / J9.2 | 47, 23 / 42, 13 | IN+ / GND de la etapa de alimentación opcional |
| J10.1 / J10.2 | 47, 28 / 37, 13 | OUT+ / GND de la etapa de alimentación opcional |
| J11.1 / J11.2 | 32, 28 / 37, 28 | Primer par del interruptor: lado ESP / lado salida de etapa |
| J11.3 / J11.4 | 37, 23 / 37, 18 | Segundo par del interruptor: lado entrada de etapa / lado TP4056 |

El interruptor de alimentación es independiente del pulsador. En encendido une J11.1 con J11.2 y J11.3 con J11.4; en apagado abre ambos pares. No es una huella de una pieza comprada ni una selección automática de fuentes. La alimentación con batería sigue sin conectarse ni ensayarse.

## Elevador a 5 V: opcional, no validado todavía

La PCB permite conectarlo entre J9 y J10 por cables. No se reserva una huella ni se afirma que un modelo específico quepa en la carcasa. Si se incluye, se debe comprobar la salida a 5 V y su respuesta bajo carga antes de alimentar el ESP. Si podemos aprovechar el regulador existente sin elevador, se documentará el enlace alternativo después de validar el módulo real; **no instalar ahora un puente directo entre J9 y J10**.

Elevar a 5 V podría mantener margen para el regulador de la SuperMini cuando disminuye la tensión de la batería. Esa ventaja es una inferencia condicionada al regulador y a la alimentación real, no un resultado probado. Añade otra conversión, consumo, espacio y posible ruido; no garantiza por sí solo estabilidad ni autonomía. Como ejemplo de funcionamiento, la [hoja del fabricante del MT3608](https://www.sunrom.com/download/919.pdf) muestra regulación a 5 V con entradas de 3/3.7/4.2 V y eficiencia variable con la carga. No se interpreta su publicidad de «2 A» como corriente de salida garantizada para nuestro montaje. No se seleccionó ni se compró ese módulo.

No conectar la batería directamente al pin 3V3. El regulador de nuestra SuperMini sigue sin identificar. La [guía del ESP32-C3](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html) describe los requisitos del chip, no el rango admitido por la entrada 5V/VIN de cualquier placa comercial.

El TP4056 tiene B y OUT separados según lo confirmado por el usuario, pero faltan identificación de protección, corriente de carga configurada y especificaciones de batería. Cargar o programar con el interruptor apagado y solo un USB conectado a la vez. No hay reparto automático de carga ni funcionamiento durante carga validado.

## Verificación y alcance

`revision_DRC.json` comprueba la PCB guardada con las reglas nuevas. `revision_geometria_conexiones.json` registra el SHA256 de ese archivo y verifica, además del pinout y las cuatro fijaciones:

- Pistas de al menos 1.5 mm únicamente en B.Cu, sin vías.
- Separación geométrica mínima entre conexiones distintas de 2 mm en esta distribución.
- Pads de 3 mm y taladros de 1 mm; B− distinto de OUT−; GND y AD0 unidos por cobre.
- Contorno de 56 × 32 mm y conservación de las posiciones de los cuatro agujeros.

No hay esquema `.kicad_sch`; se utiliza la especificación explícita `ESPECIFICACION_CIRCUITO.json` y su netlist `portadora.net`. No se afirma haber ejecutado ERC. Las huellas de los ojales son geometría propia; el agujero mecánico conserva la procedencia de la biblioteca de KiCad y su licencia adjunta.

Todavía falta cerrar alimentación, GPIO del pulsador y montaje de los módulos. La sujeción de la portadora con tornillos no sujeta por sí sola el ESP, la batería ni la IMU: deben fijarse y aislarse dentro de la carcasa. Hay cobre bajo posiciones nominales de módulos; antena, fijación rígida del sensor, soldaduras y cables requieren revisión mecánica y eléctrica antes de fabricación. Las plantillas de papel anteriores conservan validez para el contorno y los cuatro agujeros, no para validar altura o distribución final de cables.

La fresa declarada por el taller es V de 45° y punta nominal de 0.1 mm. Los agujeros de esta entrega están dimensionados para sus funciones, no para ese tamaño de punta. La ejecución de taladros y corte requiere la trayectoria/herramienta adecuada del operario. La descripción del material fue «fenólica de FR4 de una cara»; su espesor y material exactos no están verificados. No se vuelven a consultar los límites ya confirmados.

**Borrador adaptado, no aprobación de fabricación. No se generaron Gerber ni se modificaron firmware, aplicación o reportes entregados.**
