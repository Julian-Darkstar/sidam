# Diseño físico inicial de fase 4

20 de noviembre de 2026. Planteamos un dispositivo pequeño instalado externamente en la parte posterior del casco, por encima del borde de la nuca, con base desmontable inspirada funcionalmente en un intercomunicador comercial. No hemos verificado dimensiones del EJEAS Q8 ni prometemos igualdad de tamaño o compatibilidad con su base. El informe entregado de fase 3 no cambia.

## Propuesta de trabajo

El dibujo hardware/fase4/concepto/SIDAM_concepto_v01.svg es un concepto, no una pieza imprimible ni una placa fabricable. Usamos 70 × 45 × 22 mm sin base como objetivo provisional de volumen. El tamaño puede aumentar o disminuir al medir módulos, batería y conectores; la distribución mostrada no acredita que ya quepan. La carcasa y la PCB se dimensionan conjuntamente.

Proponemos carcasa de bordes redondeados, tapa atornillada, base de curvatura adaptada al casco, guía deslizante y seguro mecánico para retirar el dispositivo sin despegar la base. Debemos comprobar la holgura con cuello, chaqueta y movimiento completo de cabeza. La fijación no debe perforar ni comprimir el material protector del casco; el método adhesivo se decidirá según material y recomendaciones de su fabricante. No damos por validada resistencia al agua ni retención ante impactos.

## Pulsador

Entre las imágenes aportadas preferimos el pulsador de accionamiento horizontal Steren AU-1013 como candidato, detrás de una tecla lateral grande de carcasa, frente al interruptor con palanca y rodaja SS0505A. La selección final requiere medidas, recorrido, fuerza, pinout y tipo de contacto. La tecla debe tener apoyo y tope mecánico para no cargar la fuerza del dedo sobre las soldaduras. Si utilizamos membrana o pieza flexible, debemos ensayar su resistencia y retorno; no proporciona por sí sola una clasificación de estanqueidad.

Un pulsador común existente también sirve para ensayos eléctricos; los de cuatro patas suelen tener terminales unidos internamente y hay que identificar los pares con multímetro. No cerramos su huella basándonos solo en la foto. Para un mando lateral preferimos una pieza diseñada para accionar en esa dirección, o un pulsador montado en la pared con cable corto y conector.

La función propuesta de pulsación corta es cancelar una prealerta activa a través de la misma máquina de estados de la placa, respetando identificador y plazo. No debe confundirse con cortar alimentación. Para desactivar vigilancia fuera de una alerta podemos evaluar una pulsación larga con confirmación visible; falta acordar ese comportamiento. El apagado eléctrico será otra función. Ninguno de estos comportamientos físicos está implementado todavía.

## Electrónica y PCB

Conservaremos ESP32-C3 SuperMini y el módulo identificado como MPU6500, cableados por I2C en GPIO4 y GPIO5. La portadora será de una capa si el trazado lo permite, con puentes identificados cuando sean necesarios. No diseñaremos el ESP32 y su radio desde componentes sueltos. Verificaremos las huellas y orientación reales antes de generar archivos de fabricación. Elegiremos un GPIO libre para el pulsador tras comprobar arranque y restricciones, sin fijarlo todavía por conveniencia del dibujo.

El sensor necesita una fijación rígida y repetible; no buscamos que se mueva sobre espuma dentro de la carcasa. La placa no debe flexionarse al pulsar. La batería requiere soporte y holgura propios, sin tornillos que puedan dañarla. Debemos mantener batería, cobre y fijaciones metálicas alejados de la antena según la geometría de nuestra SuperMini. La guía de Espressif para antenas es un criterio de referencia, no una huella exacta de esta placa comercial.

Falta resolver alimentación antes del esquema: confirmar batería de 400 mAh, dimensiones y protección, módulo TP4056 exacto y corriente de carga admisible. El TP4056 es un cargador y no resuelve por sí solo la regulación ni el reparto de alimentación durante carga y uso. No conectaremos una celda de litio directamente al pin 3V3. Debemos definir regulación, protección, apagado y si el dispositivo se utilizará mientras carga. Esto condiciona tamaño y accesos USB.

## Datos que faltan

Medidas largo × ancho × alto de ESP32, IMU, TP4056 y batería incluyendo conectores; separación entre pines; modelo y talla del casco; zona disponible y su curvatura; lado de acceso al botón; proceso de fabricación de PCB y material de impresión. Se pidió confirmar uso de la batería y cargador existentes y sus medidas. Mientras esperamos esos datos avanzamos solo el concepto, sin afirmar ajuste mecánico.

## Verificación propuesta

Primero comprobar botón en banco; después fabricar una maqueta vacía para ergonomía y acceso con guantes. Verificar encaje de módulos y base antes de instalar batería. Con montaje terminado, repetir sesgo y ensayos suaves registrando señales. Los movimientos cotidianos y vibraciones constituyen casos negativos que requieren datos propios, no se dan por resueltos al tener PCB. Antes de cualquier ensayo en movimiento se comprobarán retención, autonomía y comportamiento en mesa y con moto estacionada. No se inducen caídas ni impactos sobre una persona.

## Fuentes de consulta

Steren. Micro switch de push horizontal, con 2 terminales, chásis y vástago mediano. https://www.steren.com.mx/micro-switch-de-push-horizontal-con-2-terminales-chasis-y-vastago-mediano.html

Steren. Micro switch con palanca de lámina y rodaja. https://www.steren.com.mx/micro-switch-con-palanca-de-lamina-y-rodaja.html

Espressif Systems. PCB Layout Design, ESP32-C3 Hardware Design Guidelines. https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html

## Medidas comunicadas del equipo

Confirmamos que usaremos la batería de 400 mAh y el TP4056 adquiridos. La batería mide aproximadamente 30 × 20 × 7 mm, según la medición comunicada. Se indicó que el módulo mide 0.2 cm menos; pedimos confirmar si significa 28 × 18 mm y su grosor con USB, sin convertir esa frase en una huella definitiva. El modelo y talla del casco siguen pendientes.


## Cambio de interfaz de montaje a base comercial tipo GoPro

A propuesta del equipo reutilizaremos bases comerciales con acople deslizante tipo GoPro, como las seis fotografías aportadas. Esta decisión sustituye la base curva diseñada específicamente para el casco de la revisión 01. La nueva revisión 02 conserva la carcasa compacta y propone un patín macho reemplazable fijado a ella; la base comercial queda en el casco. No añadimos el brazo articulado ni el tornillo de orientación de una cámara. El dibujo sigue siendo conceptual, sin huellas o encajes fabricables.

GoPro documenta el uso de mounting buckles y bases adhesivas curvas/planas. Es una interfaz comercial ampliamente utilizada; no encontramos en las fuentes consultadas un plano oficial completo con tolerancias de esta pareja concreta. Hay diseños públicos OpenSCAD de terceros que sirven de referencia y requieren revisar geometría, licencia y ajuste. No convertimos ninguna cota interna de esos modelos en medida garantizada de nuestro clip. No atribuimos las fotos a GoPro original sin verificar fabricante y no prometemos compatibilidad universal con todo su catálogo.

El equipo dispone de regla, no de vernier. Primero pediremos medidas exteriores y fotos con regla en el mismo plano de la pieza. Después fabricaremos únicamente una probeta del patín para probar deslizamiento, bloqueo, liberación y holgura en las dos bases existentes. La flexión de las pestañas depende del material, de la orientación de impresión y del proceso: no cerraremos el enganche ni lo integraremos definitivamente a la carcasa antes de probarlo. Podemos reutilizar el clip comercial existente como alternativa si reproducir sus pestañas no proporciona un resultado repetible; primero habrá que revisar cómo está unido y qué tornillos tiene.

Conservar el patín como pieza reemplazable permite ajustar o cambiar el enganche sin reimprimir la carcasa ni montar electrónica en cada intento. La carcasa debe permitir alcanzar las pestañas de liberación y no invadir el recorrido de entrada. El espacio de antena y las rutas de alimentación se verificarán también con el patín y sus tornillos. La selección de una base comercial no elimina la comprobación de contacto con la curvatura del casco, adhesión, espacio con nuca/chaqueta o retención mecánica. Cualquier juego entre clip y base puede introducir movimiento del sensor y requiere verificación.

Confirmamos además el TP4056 como aproximadamente 28 × 18 mm a partir de la aclaración del equipo; siguen pendientes su grosor incluyendo USB y la huella de pines. La batería sigue siendo de aproximadamente 30 × 20 × 7 mm. Estas medidas son de distribución preliminar y no se usarán para taladrar una placa sin contrastarlas.

Fuentes adicionales:

GoPro. Universal Adhesive Mount. Compatibilidad con mounting buckle estándar y recomendaciones de montaje. https://gopro.com/en/lc/shop/mounts-accessories/universal-adhesive-mounts/AACFT-011.html

GoPro. Curved + Flat Adhesive Mounts. https://gopro.com/en/re/shop/mounts-accessories/curved-plus-flat-adhesive-mounts/AACFT-001.html

Jay Abbott. GoPro Mounts [Modelos OpenSCAD de terceros; referencia pendiente de adaptación y validación]. https://github.com/j-h-a/go-pro-mounts


## Envolvente del patín medida con regla

Recibimos cuatro fotografías adicionales y medidas aproximadas de 45 × 30 × 6 mm sin el brazo elevado del clip. Conservamos originales y medidas comunicadas en hardware/fase4/referencias/base_gopro. No extraemos cotas con decimales ni posiciones de tornillos de imágenes con perspectiva. La envolvente cabe nominalmente bajo el objetivo de carcasa de 70 × 45 mm; eso no verifica que las pestañas puedan accionarse ni que el conjunto quepa en el casco.

Preparamos hardware/fase4/plantillas/volumen_carcasa_y_clip_1a1.svg como plantilla de papel al 100 %, con control de escala de 100 mm. Dibuja solo la envolvente del clip y de la carcasa, no las guías o el bloqueo. Los 22 mm propuestos siguen siendo del cuerpo de la carcasa: el clip, la base comercial y sus holguras añaden altura. Los 6 mm comunicados no son la dimensión de una base adhesiva completa ni el espesor definitivo de un patín nuevo. Antes de imprimir el enganche, debemos conocer material y proceso disponibles y contrastar una geometría de referencia con las dos bases.

## Herramientas y servicio de impresión

El equipo instaló text-to-cad y EasyGerber. La impresión se contratará a un servicio externo; no hay una impresora ni perfil de máquina propios. PLA es una posibilidad para maqueta de ajuste. TPU y PLA flexible siguen sujetos a disponibilidad; no conocemos marca, grado ni dureza Shore. No definimos tolerancias del enganche como si la impresora o el material ya estuvieran confirmados.

Para una carcasa rígida de uso exterior consultaremos también PETG o ASA. TPU puede ser candidato para tecla o junta, pero el clip necesita retención y rigidez controlada, no simplemente máxima flexibilidad. Una maqueta PLA no valida resistencia al calor, exposición al sol o durabilidad del enganche. Antes de cotizar la versión funcional se pedirán material exacto, tecnología, tolerancias de encaje y orientación de impresión.

Verificamos los catálogos disponibles de EasyGerber: no encontramos la SuperMini exacta en las búsquedas realizadas y no adoptamos los MINI/WROOM diferentes que devolvió la primera búsqueda. El Gerber es el formato de entrega de fabricación, no obliga a diseñar directamente dentro de un archivo Gerber. text-to-cad con KiCad es otra ruta para preparar huellas verificadas y exportar ese mismo formato. Los requisitos pendientes del maquinado se conservan en hardware/fase4/pcb/REQUISITOS_FABRICACION.md.

Fuentes para materiales:

Prusa Research. PLA. https://help.prusa3d.com/article/pla_2062

Prusa Research. PETG. https://help.prusa3d.com/article/petg_2059

Prusa Research. Flexible materials. https://help.prusa3d.com/article/flexible-materials_2057

## Primer modelo CAD y comprobación de maqueta

Construimos con text-to-cad 0.11.12 una maqueta paramétrica inicial en hardware/fase4/cad/carcasa_volumen.py. El cuerpo mide 70 × 45 × 20 mm, con piso y paredes de 2 mm y tapa separada de 2 mm. Incluimos postes y taladros preliminares M2 y reservas geométricas de la batería y del clip. El enganche GoPro real, electrónica y puertos todavía no forman parte de esa geometría. La envolvente de 70 × 105 × 26 mm que informa la vista de estudio corresponde a tapa colocada a un lado y bloque de clip por debajo, no al volumen de una carcasa cerrada final.

Las comprobaciones genéricas FDM con PLA devolvieron estado ok en cuerpo y tapa, pared mínima de 2 mm y sin voladizos menores de 45 grados detectados. La tapa informa posible reducción de agujeros por expansión de primeras capas. El ensamblaje de estudio no tiene solapamientos en su única pose; el resultado no cubre componentes que aún no modelamos ni retención del clip, resistencia, calor o agua. Conservamos los resultados completos y la imagen revisada en hardware/fase4/cad. No exportamos todavía archivos para pedir impresión.

El equipo confirmó fabricación de PCB por fresado CNC. Antes de cerrar las pistas y exportar Gerber necesitamos diámetros de herramienta/taladro y separaciones mínimas del taller. La regulación y protección de alimentación y las huellas verificadas de módulos siguen pendientes. No se creó ni se exportó una PCB final en esta revisión.

### Restriccion de costo y visualizacion — 20 de noviembre de 2026

No contamos con presupuesto para una secuencia de impresiones de prueba. Sustituimos esa estrategia por medicion de componentes, validacion digital, plantillas 1:1 y maquetas de papel/carton antes de solicitar una impresion al servicio. Esto reduce riesgos y gastos, pero no garantiza el ajuste de un cierre impreso sin tolerancias verificadas. Consideraremos fijar el clip comercial existente si su geometria permite una instalacion compacta.

Se prepararon renders del exterior, interior y distribucion por capas en `hardware/fase4/render/`. La PCB ilustrativa mide 60 x 34 x 1.6 mm y no define pistas ni conexiones. ESP e IMU tienen envolventes supuestas pendientes de medir; bateria y cargador usan las medidas aproximadas comunicadas. El bloque central de la maqueta anterior era una reserva de bateria, no el boton. En la nueva propuesta el boton es amarillo y lateral. Las vistas no constituyen planos de fabricacion ni una aprobacion del montaje final.

### Fijacion independiente de la PCB — revision del 20 de noviembre

Sustituimos las muescas por cuatro agujeros cerrados y soportes propios de la PCB integrados en el fondo. Los tornillos de la tapa son independientes, permitiendo mantenimiento sin liberar la electronica. La PCB nominal pasa de 60 x 34 a 56 x 32 mm, con agujeros propuestos de 2.4 mm en centros (±24, ±13) mm; se gira el ESP y se reubica el sensor, conservando la carcasa de 70 x 45 x 22 mm. Faltan huellas reales, tornilleria definitiva, reserva de cobre y validacion mecanica. La comprobacion de interferencias no detecta volumen compartido entre las 50 piezas representadas; no demuestra resistencia ni ajuste real. La revision FDM PLA conserva dos advertencias en los vanos ilustrativos de boton y USB: deben resolverse antes de fabricar, sin implicar nuevas impresiones de prueba.

### Propuestas separadas y referencia pública del clip

Corregimos la IMU usando la fotografía del montaje: ocho terminales VCC, GND, SCL, SDA, XDA, XCL, AD0 e INT, más dos agujeros de fijación. La representamos acostada para conservar un perfil bajo; falta medir la pieza real. Separamos la propuesta de distribución de PCB (`hardware/fase4/pcb/PROPUESTA_PCB.md`) de la carcasa (`hardware/fase4/cad/PROPUESTA_CARCASA.md`). No hay aún PCB ruteada ni archivos Gerber.

Los rieles están en la base comercial del casco. La carcasa llevará un clip macho desmontable. Buscamos una referencia pública y adaptamos la zona de unión del modelo STEP de meowCarrier (licencia MIT y revisión conservadas en referencias). Añadimos un suplemento con tres tornillos sin perforar el perfil de deslizamiento. Esto es una referencia compatible declarada por su autor, no una especificación universal oficial ni una comprobación en nuestra base. Caja 22 mm + clip adaptado 13 mm = 35 mm nominales sin base adhesiva. Conservamos como alternativa reutilizar el clip comercial para reducir costo y riesgo. No encargamos pruebas impresas. La revisión FDM PLA del clip no tiene errores de pared tras corregir restos del recorte y el suplemento, pero conserva un voladizo pendiente de orientación o soporte; no valida flexibilidad ni retención.

### PCB nativa 2D y maqueta de papel

Creamos un proyecto KiCad 10 editable con la placa sin componentes, contorno 56 x 32 mm, cuatro agujeros de 2.4 mm y pistas únicamente B.Cu. Se dibuja el circuito conocido USB + IMU (3V3, GND, GPIO4/SDA, GPIO5/SCL, AD0 a GND mediante puente de alambre). El conector de botón es solo una reserva aislada y no se ha definido el circuito de batería. La separación de 0.25 mm y anchos 0.5/0.8 mm son provisionales hasta recibir capacidades CNC. DRC sin errores ni advertencias; revisión de conexiones contra especificación explícita, no ERC de un esquema todavía inexistente. No exportamos Gerber ni aprobamos fabricación. El ZIP incluye proyecto, bibliotecas, referencias y revisiones.

Preparamos una hoja de papel doblable a escala 1:1 en tamaños Carta y A4. Representa el cuerpo nominal de 70 x 45 x 22 mm, tapa suelta y una tarjeta de PCB. Lleva pestañas de pegado, líneas de corte y doblez y una barra de 100 mm para verificar impresión al 100%. Se revisó cada PDF renderizado y sus dimensiones. La caja de papel no reproduce esquinas redondeadas, paredes de 2 mm ni clip; el clip propuesto añade 13 mm al cuerpo. Esta maqueta sustituye pruebas de impresión de volumen en esta etapa, sin afirmar ajuste mecánico final.


## Revisión 2 de PCB: USB izquierdo y conexiones de batería

Creamos una revisión independiente en `hardware/fase4/pcb/kicad_usb_izq_bateria` y una copia compatible con KiCad 10 en `hardware/fase4/pcb/kicad10_usb_izq_bateria`. Conservamos el contorno de 56 × 32 mm y los cuatro agujeros; el ESP se gira para orientar su USB a la izquierda. Las plantillas de papel previas siguen sirviendo para comparar el contorno y los agujeros, aunque no validan todavía accesos a USB ni espacio de conectores/cables. La carcasa necesita revisar su ventana izquierda para introducir el cable.

Añadimos puntos separados de batería, B+/B− y OUT+/OUT− del TP4056. El usuario confirmó esos terminales separados; todavía debemos verificar los chips de protección, la corriente configurada y las especificaciones de la batería. No conectamos B− con OUT− por cobre. La alimentación propuesta conserva una interfaz por cables para decidir entre una etapa adicional y el regulador existente de la SuperMini, sin imponer la compra del elevador. El regulador de nuestra placa sigue sin identificar y la alternativa sin elevador no está autorizada para conectarse físicamente. No conectaremos batería directamente a 3V3.

El interruptor de alimentación es separado del pulsador de cancelación. El conector de cuatro cables propuesto abre dos circuitos en apagado; todavía no representa una pieza comprada ni una selección automática entre USB y batería. Programación: apagado y USB del cargador desconectado. Carga: apagado y USB del ESP desconectado. No usar los dos USB a la vez. El uso durante carga queda fuera de este borrador. El pulsador sigue como reserva aislada sin GPIO.

La revisión usa pistas solo en B.Cu y un puente obligatorio J4 de alambre por arriba: une la tierra de la IMU con el retorno del sistema y AD0. Se documenta porque sin ese puente la IMU carece de retorno. Las conexiones y el DRC se comprueban en ambos archivos guardados, incluido el compatible. El DRC no certifica la alimentación, la antena ni el montaje real. Faltan límites CNC, medidas de módulos y revisión de la zona de antena antes de Gerber. No hemos fabricado, soldado, probado batería ni modificado firmware en esta revisión.

Para decidir si omitimos el elevador, debemos identificar el regulador de la SuperMini y comprobar su entrada/USB, caída de tensión y respuesta con batería descargándose y Bluetooth activo. Las [guías de Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html) describen los límites del chip; no demuestran el rango de entrada del módulo comercial que tenemos. No presentamos autonomía ni estabilidad con batería como resultados medidos.


## Revisión 3: adaptación del borrador a los límites del taller

El usuario aclaró 1.5 mm de ancho y 1.5 mm de separación mínimos, con fresa V de 45° y punta de 0.1 mm. Aplicamos esos límites sin volver a consultarlos. Como las filas de los módulos a paso de 2.54 mm no admiten 1.5 mm libres entre sus pads, sustituimos su conexión directa por cables cortos a ojales más separados. La portadora conserva 56 × 32 mm y los cuatro agujeros para tornillos. Esto mantiene válida la plantilla anterior para el contorno y las fijaciones, sin validar todavía altura, cables, acceso USB o soportes de módulos.

La PCB guarda pistas horizontales de 1.5 mm en B.Cu, sin vías ni puente de alambre J4: tierra del sensor y AD0 quedan unidos por cobre. Los ojales tienen cobre de 3 mm, taladro de 1 mm y paso mínimo de 5 mm. La separación mínima medida entre cobres de conexiones distintas es de 2 mm. Verificamos ambos archivos guardados con KiCad DRC sin errores ni advertencias, además del pinout, dimensiones, agujeros, anchos y separaciones por lectura de la geometría real. El informe registra SHA256 de cada PCB. No hay esquema para ERC; conservamos especificación explícita y netlist. No se fabricó ni probó hardware nuevo.

La entrega editable está en `hardware/fase4/pcb/SIDAM_PCB_CNC_1p5_preliminar.zip`; incluye KiCad 10, fuente de desarrollo, imagen 2D, mapa de 26 puntos de soldadura e informes. No incluye Gerber ni aprobación de fabricación: debemos cerrar alimentación, pulsador y montaje de módulos. B− permanece separado de OUT− en cobre.

Se conserva la interfaz por cables para un elevador a 5 V opcional. Consideramos que podría dar margen al regulador existente al bajar la batería, pero no presentamos esa mejora como medida ni garantizada. Otra conversión implica pérdidas y posible ruido; su tamaño también afecta a la carcasa. La [hoja del MT3608](https://www.sunrom.com/download/919.pdf) se consulta solo como referencia de un convertidor, sin elegir ese módulo ni asumir su corriente anunciada como corriente de salida garantizada. El regulador de nuestra SuperMini sigue sin identificar; J9/J10 permanecen sin cableado externo hasta validar la alimentación.


## Revisión 4: distribución legible por componentes y verificación en papel

Atendimos la preferencia del usuario por una PCB visualmente organizada como la revisión 2, con ESP a la izquierda, sensor a la derecha y alimentación agrupada. Para mantener pistas y separaciones de al menos 1.5 mm sin recurrir a headers incompatibles, ampliamos la portadora a 62 x 38 mm y conservamos las conexiones por cables cortos. Se identifican explícitamente ESP32-C3 SuperMini, sensor MPU6500 (módulo rotulado MPU6050/GY-521), TP4056, batería de 400 mAh, interruptor, pulsador reservado y elevador opcional.

Al comparar el contorno ampliado con los postes reales declarados en `cad/producto_visual.py`, detectamos interferencia en sus esquinas iniciales. La corregimos con esquinas R14, conservando los cuatro agujeros de 2.4 mm y la distancia de 48 x 26 mm entre tornillos. Los centros relativos al centro siguen siendo (+/-24,+/-13), por lo que no cambiamos la ubicación de los soportes de PCB. Los postes de tapa independientes, en (+/-30,+/-17) con radio 3 mm, quedan fuera del contorno con unos 0.69 mm nominales de holgura en planta. El contorno también queda dentro del interior nominal 66 x 41 mm R6. Esta verificación es solo en planta; no reemplaza comprobación de tolerancias, alturas, antena, cables, soldaduras o montaje real.

La fuente nativa y la copia KiCad 10 pasan DRC sin errores ni advertencias con las reglas 1.5/1.5 mm. La separación mínima medida en la geometría guardada es aproximadamente 1.99 mm. Los informes identifican los archivos mediante SHA256. No hay esquema para ERC ni resultados de una prueba eléctrica nueva.

Generamos PDF Carta y A4 con tres páginas cada uno: PCB con nombres y comparación con carcasa; vistas de carcasa y tarjetas nominales de módulos; plantilla para recortar y doblar con tarjeta de PCB. La geometría de cobre y contorno procede de la PCB guardada compatible, no de una captura ampliada. Verificamos la longitud de las barras de 100 mm en cada página, tamaño de hoja, preferencia de impresión sin escalado y lectura de nombres; revisamos visualmente las seis páginas renderizadas. La maqueta reproduce el volumen exterior 70 x 45 x 22 mm y no el espesor real de pared ni un enganche funcional.

La carpeta `hardware/fase4/papel/revision4/` y el paquete `hardware/fase4/pcb/SIDAM_revision4_PCB_y_plantillas.zip` sustituyen las tarjetas previas de PCB para esta revisión. El CAD visual anterior aún tiene una placa de volumen antigua; no se presenta como ensamblaje final de esta PCB. Alimentación, GPIO de pulsador, puertos y sujeción de módulos permanecen pendientes antes de fabricación. No se enviaron archivos al fabricante ni se generaron Gerber.

## Costos de fabricación mecánica y montaje (fase 4, reportado el 1-dic-2026)

| Concepto | Detalle | Costo (MXN) |
|---|---|---|
| Carcasa impresa en 3D (definitiva) | Cuerpo de la carcasa | 130 |
| Carcasa impresa en 3D (prueba) | Impresión de ajuste previa | 40 |
| Tapa y botón (corregidos) | Reimpresión con medidas corregidas | 50 |
| Kit de bases de montaje tipo GoPro | Base para fijar el dispositivo al casco/moto | 143 |
| Tornillería e insertos | M4×8 (fijación de la PCB), M4×16 (tapa), M2×12 (base), insertos de latón M2×4×3.5 (tornillos de la base de la moto) | ≈ 20 |
| **Total mecánico** | | **≈ 383** |

Notas:
- Con respecto a la restricción del 20-nov ("sin presupuesto para impresiones de prueba"), al final sí se hizo **una** impresión de prueba de 40 MXN. La corrección de medidas de la tapa y el botón costó 50 MXN más. Mientras tanto, las maquetas de papel y la validación digital redujeron las iteraciones.
- La tornillería es un costo aproximado.
- Falta sumar la electrónica: ESP32-C3 SuperMini, GY-521, batería, TP4056, interruptor, botón y PCB/cableado.
- Imágenes del reporte: para la tornillería, los insertos de latón y el kit de montaje se usarán imágenes genéricas de internet, citando su fuente.

## Costo total del prototipo (2-dic-2026)

Fuentes de los precios:
- Electrónica comprada el 2-oct: capturas de compra en `informe/evidencia_compra/`.
- Botón y switch: precios publicados por Steren al 2-dic-2026.
- Cable y piezas mecánicas: lo que reportó el equipo.

| Concepto | Detalle | Pagado (MXN) | Usado en 1 casco (MXN) |
|---|---|---|---|
| ESP32-C3 SuperMini | 1 pieza | 88.95 | 88.95 |
| Módulo de carga TP4056 USB-C | paquete de 10 | 87.99 | 8.80 |
| GY-521 (MPU-6500) | paquete de 5 | 268.00 | 53.60 |
| Batería LiPo de 400 mAh | 1 pieza | 84.16 | 84.16 |
| Micro switch de push horizontal (botón) | Steren AU-1013 | 2.00 | 2.00 |
| Switch miniatura de balancín 1P1T (encendido) | Steren BTS-09 | 9.00 | 9.00 |
| Cable rojo y negro | 1 m de cada uno por $8; se usaron ≈4 cm de cada uno | 8.00 | 0.32 |
| **Subtotal electrónica** | | **548.10** | **246.83** |
| Carcasa impresa en 3D | definitiva | 130.00 | 130.00 |
| Carcasa de prueba | impresión de ajuste | 40.00 | — |
| Tapa y botón con medidas corregidas | reimpresión | 50.00 | 50.00 |
| Kit de bases de montaje tipo GoPro | kit completo | 143.00 | 143.00 |
| Tornillos e insertos | M4×8, M4×16, M2×12, insertos de latón M2×4×3.5 | ≈20.00 | ≈20.00 |
| **Subtotal mecánico** | | **≈383.00** | **≈343.00** |
| **Total** | | **≈931.10** | **≈589.83** |

Notas:
- "Pagado" es lo que costó desarrollar el prototipo, con paquetes completos y la impresión de prueba. "Usado en 1 casco" prorratea los paquetes y deja fuera la prueba: es el costo aproximado de reproducir una unidad.
- El kit de montaje se cuenta completo, aunque sobran bases.
- Supuesto: los $8 del cable cubren los dos metros, rojo y negro.
- La PCB se cuenta como cableado; no se encargó una PCB fabricada.
- El teléfono, la GoPro prestada y el intercomunicador no se incluyen: no son parte del dispositivo.
