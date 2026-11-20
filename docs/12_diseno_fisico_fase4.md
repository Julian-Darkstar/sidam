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
