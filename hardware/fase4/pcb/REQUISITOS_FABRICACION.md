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
