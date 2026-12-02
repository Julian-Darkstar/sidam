# Requisitos para la PCB portadora SIDAM

20 de noviembre de 2026. El equipo solicitó una placa de una capa de cobre, para fabricar localmente a partir de Gerber. Mantendremos los módulos existentes: ESP32-C3 SuperMini, IMU identificada como MPU6500 y cargador TP4056. No se sustituirán por circuitos integrados sin autorización ni por coincidencia parcial de nombre en un catálogo.

## Herramientas y formato de entrega

Revisamos EasyGerber y text-to-cad. EasyGerber permite buscar componentes y generar/exportar placas; la búsqueda ESP32-C3 SuperMini devolvió módulos Espressif MINI/WROOM diferentes, y la búsqueda SuperMini no encontró coincidencia. Esos resultados no verifican la huella de nuestra placa. No se creó una placa con una pieza sustituta.

text-to-cad permite editar PCB y esquemas nativos KiCad y exportar Gerber. Por tanto, el fabricante no necesita utilizar la misma aplicación de diseño que nosotros. Si el catálogo no dispone de los módulos exactos, podemos representar sus conectores o preparar huellas en KiCad una vez verificadas medidas y asignaciones de pines. No entregaremos huellas aproximadas como fabricación final.

La entrega deberá incluir la capa de cobre utilizada, contorno y taladros en el formato que acepte el fabricante; los taladros normalmente se entregan en Excellon aparte del Gerber. Debemos confirmar si quiere archivo comprimido por capas, orientación, unidades y si él realiza el espejo para fresado. No aplicar espejo por suposición. No pedir fabricación ni generar un diseño final antes de acordar sus límites.

## Datos pendientes con el fabricante

Proceso: fresado CNC o grabado químico; material y grosor de placa; ancho mínimo de pista; separación mínima; diámetros de fresa y taladros; margen cobre-contorno; taladros metalizados o sin metalizar; posibilidad de puentes de alambre y cómo deben indicarse. Se preguntó al equipo cuál es el proceso disponible. Si no hay metalizado, los componentes y uniones deberán poder soldarse con acceso real a la cara de cobre.

## Decisiones eléctricas pendientes

Definir alimentación desde batería, regulación, protección, corriente de carga y uso mientras carga. El TP4056 no proporciona por sí solo el suministro regulado completo. Verificar dimensiones y pines de los módulos comerciales y elegir GPIO de pulsador tras revisar arranque. Las señales actuales de sensor siguen siendo SDA GPIO4, SCL GPIO5 y AD0 a tierra. Conservar puntos de prueba accesibles y zona libre de antena según la SuperMini real.

Esta ficha establece requisitos; no es un esquema revisado, una PCB trazada ni un paquete Gerber listo para fabricar.

## Proceso confirmado

El equipo confirmó fresado CNC para la fabricación local. Quedan por confirmar diámetros de fresa y taladro, anchos y separaciones mínimos, espesor y material de placa, origen/unidades y tratamiento del espejo en su programa CAM. El diseño de una cara no asumirá metalizado de agujeros ni vías entre capas.

## Aclaracion sobre puentes

Los puentes de alambre son una decision de nuestro diseño y montaje, no requieren permiso del fabricante si nosotros los soldamos. Solo corresponde consultar si el servicio incluye el montaje o si el presupuesto debe incluirlos. La consulta enviada puede omitir esa pregunta. Se prioriza costo bajo; confirmar si cobra por area, tiempo o minimo antes de forzar una miniaturizacion que complique el fresado.

## Límites recibidos del taller y aclarados por el equipo

El usuario confirmó **1.5 mm de ancho mínimo de pista y 1.5 mm de separación mínima entre cobres**. Tomamos ambos como restricciones del diseño, sin volver a consultar lo mismo al fabricante. La herramienta declarada es una fresa en V de 45° con punta nominal de 0.1 mm. El taller solicita dimensiones y Gerber para cotizar. El montaje de componentes y puentes lo hará nuestro equipo.

La revisión 2 existente emplea pistas de 0.5/0.8 mm y separación de 0.25 mm: **no cumple estos límites del taller**, aunque su DRC con reglas anteriores esté limpio. No enviar su archivo como fabricación aprobada. Será necesario cambiar las reglas y redistribuir las conexiones antes de exportar Gerber.

Los pads nominales actuales de 1.7 mm, separados a un paso de 2.54 mm, dejan solo 0.84 mm entre bordes. Por ello, aumentar solamente el ancho de las pistas no resuelve la incompatibilidad. La siguiente adaptación deberá estudiar puntos de soldadura más separados y cables cortos hacia los módulos existentes, conservando su fijación mecánica; no asumir que las filas estándar pueden soldarse directamente a esta portadora con separación de 1.5 mm.

El usuario señala que podrán realizar agujeros con la herramienta indicada. Registramos esa disponibilidad, sin equiparar el ancho de punta de 0.1 mm con un diámetro de taladro pasante validado: el perfil en V aumenta el ancho de corte con la profundidad. Conservaremos agujeros dimensionados para terminales y tornillos reales, en lugar de reducirlos a 0.1 mm. La elección de herramienta y trayectoria para ejecutarlos corresponde al operario.

El material fue descrito por el taller como «placa fenólica de FR4 de una cara». Registramos literalmente esa descripción; el espesor real sigue sin conocerse y no se afirma una identificación verificada del laminado. Las menciones anteriores a consultas pendientes de ancho y separación quedan sustituidas por los valores de esta sección.


## Adaptación ejecutada en la revisión 3

Aplicamos los límites confirmados en la nueva carpeta `kicad_cnc_1p5` y en su copia `kicad10_cnc_1p5`. El proyecto declara mínimos globales y de clase de 1.5 mm. Las pistas guardadas miden 1.5 mm; una medición adicional de pads y segmentos da una separación mínima entre conexiones distintas de 2 mm. KiCad DRC no reporta errores ni advertencias en ambas copias. Se mantienen dimensiones y cuatro fijaciones, con ojales de cobre de 3 mm, taladros de 1 mm y paso mínimo de 5 mm para cables, sin filas de 2.54 mm. El espesor nominal, alimentación, pulsador y montaje real continúan como pendientes explícitos; no se emitieron Gerber.
