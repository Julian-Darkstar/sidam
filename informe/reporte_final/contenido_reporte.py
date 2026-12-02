# -*- coding: utf-8 -*-
"""Contenido del reporte final de SIDAM (estructura a-l de la rubrica).

Bloques: ('title'|'subtitle'|'center'|'h1'|'h2'|'h3'|'p'|'caption'|'code', texto),
('bullets'|'numbers', [items]), ('img', archivo, ancho_pt), ('table', filas, anchos_pt_o_None),
('pagebreak',). En los textos, **negrita**. En las celdas de tabla, 'img:archivo' inserta la imagen.
"""

FIG = {}


def fig(n, text):
    FIG[n] = text
    return ('caption', f'Figura {len(FIG)}. {text}')


B = []
a = B.append

# ---------------- Portada ----------------
a(('center', 'Tecnológico Nacional de México en Celaya'))
a(('center', 'Lenguajes de Interfaz · Grupo A'))
a(('img', 'fig01_logo_sidam.png', 210))
a(('title', 'SIDAM'))
a(('subtitle', 'Sistema Integrado de Detección de Accidentes para Cascos de Motocicleta'))
a(('center', '**Reporte final del proyecto (fase 4: integración física, pruebas y cierre)**'))
a(('center', 'Integrantes del equipo:'))
a(('center', 'Godínez Ramírez Nicolás\nJiménez Cortés Julián Moisés\nLeón Hurtado Arturo\nLópez Gómez Ismael\nRivera Torres Juan Ángel'))
a(('center', 'Docente: Carlos Gerardo Euresty Uribe'))
a(('center', 'Celaya, Guanajuato, 3 de diciembre de 2026'))
a(('pagebreak',))

# ---------------- Resumen ejecutivo ----------------
a(('h1', 'Resumen ejecutivo'))
a(('p', 'Construimos y probamos un dispositivo de bajo costo que se monta en el casco, detecta una posible caída y, si el motociclista no cancela en 15 segundos, envía su ubicación por SMS a un contacto de confianza y lo llama. En un recorrido real de 26 minutos en motocicleta, el sistema funcionó sin desconexiones ni pérdidas de lectura. La única falsa alarma, provocada por un tope, se canceló con el botón del casco y quedó corregida en el firmware final, que con la regla nueva clasifica correctamente los 31 eventos medidos en las tres sesiones de prueba.'))
a(('h3', 'Tema'))
a(('p', 'Detección de accidentes de motocicleta con un sensor inercial (acelerómetro y giroscopio) en el casco, un microcontrolador ESP32-C3 programado en C y ensamblador RISC-V, comunicación Bluetooth de bajo consumo (BLE) y una aplicación Android que avisa a un contacto.'))
a(('h3', 'Problema'))
a(('p', 'Después de un siniestro, el motociclista puede quedar inconsciente o sin posibilidad de pedir ayuda, y los sistemas comerciales de detección de choques suelen formar parte de intercomunicadores de alto costo.'))
a(('h3', 'Objetivo'))
a(('p', 'Desarrollar un prototipo funcional montado en un casco que detecte el patrón físico de una caída, permita cancelar las falsas alarmas y notifique de forma automática a un contacto de confianza con la ubicación del usuario.'))
a(('h3', 'Metodología'))
a(('p', 'Prototipado iterativo en cuatro fases (hardware, adquisición, detección y BLE, integración física). Cada cambio del detector se validó primero con pruebas automatizadas en la computadora y después con sesiones físicas etiquetadas: dispositivo en la mano, montado en el casco y en un recorrido en motocicleta grabado con una GoPro, cuya telemetría usamos como referencia independiente.'))
a(('h3', 'Resultados'))
a(('bullets', [
    'Clasificación correcta de 9/9 eventos en la mano, 7/7 montado en el casco y 15/15 candidatos del recorrido en moto con la regla final (antes de los ajustes: 6/9, 6/7 y 14/15).',
    '26 minutos de recorrido con 312 reportes de salud, 0 % de lecturas perdidas, 0 reinicios del sensor y 0 desconexiones BLE.',
    'Tras vencer la prealerta, el SMS con la ubicación (precisión de ±42 m) y la llamada salieron 4.7 s después, tiempo que dejamos para que terminara el aviso de voz.',
    'La rutina en ensamblador RISC-V que desempaqueta cada lectura del sensor tarda 141 ciclos frente a 223 de su versión en C (37 % menos) y se ejecuta 100 veces por segundo.',
    'Actualización del firmware por Bluetooth (OTA) de 555 KB en 79 s, con verificación de la imagen y regreso automático a la versión anterior si la nueva falla.',
    'Costo del prototipo: $931.10 pagados durante el desarrollo y $589.83 por unidad reproducida.',
]))
a(('h3', 'Conclusión'))
a(('p', 'La combinación de impacto, giro y una consecuencia física (inclinación final con giro alto, caída libre seguida de un golpe real o un golpe muy fuerte) separa las caídas del casco de los movimientos de conducción que probamos. El prototipo cumple el entregable de la fase 4: está montado en un casco, funciona con batería y con la app cerrada, y completa la cadena desde el sensor hasta la llamada al contacto. Falta medir autonomía de batería y alcance, y repetir pruebas en más recorridos antes de considerarlo un sistema de seguridad.'))
a(('h3', 'Tiempo de elaboración'))
a(('p', 'Del 17 de agosto al 3 de diciembre de 2026 (16 semanas), en cuatro fases: fundamentación y hardware (17-ago a 11-sep), adquisición I2C (pruebas del 15-oct), algoritmo y BLE (16 a 19-nov) e integración física y pruebas de campo (20-nov a 2-dic, con el recorrido en moto el 2 de diciembre).'))
a(('pagebreak',))

# ---------------- b) Planteamiento ----------------
a(('h1', 'Planteamiento del problema'))
a(('p', 'La Organización Mundial de la Salud estimó 1.19 millones de muertes anuales por siniestros viales (OMS, 2023), y advierte que las demoras en la atención posterior a un siniestro agravan sus consecuencias (OMS, 2026). Los motociclistas están entre los usuarios más expuestos. En México, el INEGI registra los accidentes de tránsito en zonas urbanas y suburbanas mediante el programa ATUS (INEGI, s.f.); lo citamos como fuente oficial de contexto, sin cifras propias.'))
a(('p', 'Cuando un motociclista cae y queda inconsciente o en un lugar aislado, nadie sabe que necesita ayuda. Existen sistemas comerciales que detectan choques, como los intercomunicadores Cardo, pero son costosos y no publican cómo deciden. Nuestro proyecto explora si con componentes de bajo costo y programación de interfaces (I2C, BLE, ensamblador y Android) se puede construir un aviso automático confiable.'))
a(('p', '**Pregunta central:** ¿es posible que un dispositivo de bajo costo montado en el casco distinga una caída de los movimientos normales de conducción y avise automáticamente a un contacto de confianza, sin generar falsas alarmas durante un recorrido real?'))

# ---------------- c) Justificacion ----------------
a(('h1', 'Justificación'))
a(('p', 'El tiempo que pasa entre un accidente y la llegada de ayuda depende de que alguien se entere. Un aviso automático con la ubicación reduce ese tiempo cuando el motociclista no puede llamar. Los dispositivos comerciales con esta función cuestan varias veces más que nuestro prototipo, cuyo costo por unidad es de $589.83.'))
a(('p', 'Para la materia de Lenguajes de Interfaz, el proyecto reúne los niveles de interfaz que estudiamos: comunicación serial síncrona con el sensor (I2C) a nivel de registros, una rutina crítica en ensamblador RISC-V justificada por medición, comunicación inalámbrica BLE con un protocolo propio de mensajes, actualización del firmware por radio y una interfaz de usuario en Android. Cada interfaz se probó con hardware real.'))

# ---------------- d) Objetivos ----------------
a(('h1', 'Objetivos'))
a(('h2', 'Objetivo general'))
a(('p', 'Diseñar, programar e implementar un prototipo acoplable a un casco de motocicleta que, con un microcontrolador ESP32-C3 y un sensor inercial, detecte el patrón físico de una caída y se comunique por Bluetooth de bajo consumo con un teléfono que avise a un contacto de confianza.'))
a(('h2', 'Objetivos específicos'))
a(('numbers', [
    'Comunicar la ESP32-C3 con la unidad de medición inercial por I2C, con recuperación ante fallas del bus.',
    'Escribir en ensamblador RISC-V la rutina que se ejecuta con más frecuencia (desempaquetado de cada lectura) y medir su ganancia frente a C.',
    'Desarrollar un algoritmo de detección que combine impacto, giro y consecuencia física, y calibrarlo con sesiones de prueba etiquetadas para reducir falsos positivos.',
    'Programar un servicio BLE cifrado con emparejamiento, prealerta cancelable de 15 s con botón físico y actualización del firmware por radio.',
    'Desarrollar una app Android que funcione con la app cerrada, avise por voz y envíe la ubicación por SMS y una llamada al contacto de confianza.',
    'Integrar el sistema en una carcasa con batería montada en el casco y validarlo en un recorrido real en motocicleta.',
]))

# ---------------- e) Marco teorico ----------------
a(('h1', 'Marco teórico y estado del arte'))
a(('h2', 'Unidad de medición inercial (IMU)'))
a(('p', 'Una IMU de tecnología MEMS reúne un acelerómetro y un giroscopio de tres ejes. El acelerómetro mide aceleración en unidades de g (aceleración de la gravedad), incluida la gravedad misma: en reposo la magnitud del vector es cercana a 1 g en cualquier orientación. El giroscopio mide velocidad angular en grados por segundo. Usamos un módulo GY-521 vendido como MPU6050, cuyo registro de identificación WHO_AM_I devuelve 0x70, valor del MPU6500 (TDK InvenSense, s.f.). En la versión final configuramos los rangos máximos, ±16 g y ±2000 °/s, para no saturar el sensor durante impactos.'))
a(('img', 'c03_gy521.jpg', 120))
a(fig('gy521', 'Módulo GY-521 usado como IMU (captura de compra propia).'))
a(('h2', 'Bus I2C'))
a(('p', 'I2C es un bus serial síncrono de dos líneas: SDA para datos y SCL para el reloj, con resistencias que mantienen las líneas en nivel alto (NXP Semiconductors, 2021). El maestro direcciona al sensor (0x68) y lee o escribe registros. Leemos los 14 bytes de aceleración, temperatura y giro en una sola ráfaga a partir del registro 0x3B, a 100 lecturas por segundo, con los pines GPIO4 (SDA) y GPIO5 (SCL) de la ESP32-C3 (Espressif Systems, s.f.-b).'))
a(('img', 'fig03_diagrama_conexiones_i2c.png', 400))
a(fig('i2c', 'Conexión I2C entre la ESP32-C3 SuperMini y el GY-521.'))
a(('h2', 'ESP32-C3, arquitectura RISC-V y ensamblador'))
a(('p', 'La ESP32-C3 tiene un procesador RISC-V de 32 bits con las extensiones I (enteros), M (multiplicación) y C (instrucciones comprimidas), es decir RV32IMC, a 160 MHz, e integra Bluetooth LE (Espressif Systems, s.f.-a). RISC-V es una arquitectura de carga y almacenamiento: las operaciones trabajan sobre registros y la memoria solo se accede con instrucciones como lbu (cargar byte) o sh (guardar media palabra) (Waterman y Asanović, 2019). La convención de llamadas reserva a0–a7 para argumentos y resultados y t0–t6 para temporales que la función llamada puede usar sin guardarlos. Una rutina corta en ensamblador se justifica donde el código se ejecuta con mucha frecuencia y la ganancia se puede medir; en el resto del programa C es más claro y seguro.'))
a(('img', 'c01_esp32c3.jpg', 120))
a(fig('esp', 'ESP32-C3 SuperMini (captura de compra propia).'))
a(('h2', 'Bluetooth de bajo consumo (BLE)'))
a(('p', 'BLE organiza los datos en un perfil GATT: servicios que contienen características con operaciones de lectura, escritura y notificación (Gómez et al., 2012; Espressif Systems, s.f.-d). El emparejamiento con vinculación (bonding) genera llaves que se guardan en ambos equipos; con Secure Connections el enlace queda cifrado y las características pueden exigir cifrado para leerse o escribirse. Usamos la pila NimBLE de ESP-IDF.'))
a(('h2', 'Actualización por radio (OTA)'))
a(('p', 'ESP-IDF permite dividir la memoria flash en dos particiones de aplicación: mientras una ejecuta el programa, la otra recibe la versión nueva. Al terminar se verifica la imagen y se cambia la partición de arranque. Con la función de regreso automático, la versión nueva arranca a prueba y debe confirmarse; si se reinicia antes, el cargador de arranque vuelve a la anterior (Espressif Systems, s.f.-e).'))
a(('h2', 'Detección de caídas y de accidentes'))
a(('p', 'Los algoritmos clásicos de detección de caídas con acelerómetro comparan la magnitud de la aceleración con umbrales (Bourke et al., 2007), y añadir el giroscopio ayuda a separar caídas de actividades cotidianas (Bourke y Lyons, 2008). Las bases de datos como SisFall reúnen caídas y movimientos etiquetados para evaluar estos métodos (Sucerquia et al., 2017). Para cascos, la patente US10897947B2 combina caída libre, colisión y quietud posterior (Livall, 2021). Cardo Systems ofrece detección de choques en sus intercomunicadores con cuenta regresiva cancelable y envío de la ubicación, pero no publica su algoritmo (Cardo Systems, s.f.). Tomamos de estas fuentes la idea de combinar varias señales y una ventana de cancelación, y calibramos nuestros umbrales con mediciones propias.'))
a(('h2', 'Aplicación Android en segundo plano'))
a(('p', 'Para que la app siga conectada con el casco cerrada, usamos un servicio en primer plano del tipo dispositivo conectado (Android Developers, s.f.-d). La alerta usa una notificación de pantalla completa que se muestra sobre la pantalla de bloqueo, el motor de texto a voz del sistema (Android Developers, s.f.-e), SmsManager para enviar el SMS y TelecomManager para iniciar la llamada (Android Developers, s.f.-f; s.f.-g).'))
a(('img', 'fig04_arquitectura_sistema.png', 460))
a(fig('arq', 'Arquitectura del sistema SIDAM: casco, teléfono y contacto (elaboración propia).'))

# ---------------- f) Hipotesis ----------------
a(('h1', 'Hipótesis'))
a(('p', 'Un detector que exige, además del impacto y el giro, una consecuencia física (inclinación final de al menos 40° con giro alto, caída libre seguida de un golpe de al menos 6 g, o un golpe de al menos 8 g), ejecutado en la ESP32-C3 a 100 lecturas por segundo, clasifica correctamente las caídas del casco y los movimientos cotidianos de nuestras sesiones de prueba, sin falsas alarmas durante un recorrido real en motocicleta, y el sistema avisa al contacto de confianza en menos de 10 segundos después de vencer la prealerta.'))

# ---------------- g) Metodologia ----------------
a(('h1', 'Metodología'))
a(('h2', 'Tipo de investigación'))
a(('p', 'Investigación aplicada de tipo experimental, con desarrollo por prototipado iterativo de sistemas embebidos. En cada incremento definimos el alcance, lo implementamos, lo probamos con pruebas automatizadas en la computadora y con hardware real, y corregimos antes de avanzar. Los umbrales del detector se ajustaron a partir de sesiones etiquetadas: cada movimiento se realizó a propósito y se comparó lo que esperábamos con lo que decidió el detector.'))
a(('h2', 'Plan de trabajo'))
a(('table', [
    ['Fase', 'Periodo planeado', 'Entregable', 'Estado'],
    ['1. Fundamentación y hardware', '17-ago a 11-sep', 'Componentes, circuito, encendido', 'Concluida'],
    ['2. Interfaz I2C y adquisición', '14-sep a 9-oct', 'Lectura de 6 ejes, filtro EMA, gráficas', 'Concluida (pruebas el 15-oct)'],
    ['3. Detección e interfaz BLE', '12-oct a 6-nov', 'Detector, prealerta, app de pruebas', 'Concluida (16 a 19-nov)'],
    ['4. Integración, pruebas y cierre', '9-nov a 4-dic', 'Prototipo en casco y demostración', 'Concluida (2-dic)'],
], None))
a(('h2', 'Herramientas'))
a(('bullets', [
    '**Hardware:** ESP32-C3 SuperMini, GY-521 (MPU6500), TP4056 USB-C, batería LiPo de 400 mAh, botón e interruptor, PCB fresada por CNC y carcasa impresa en 3D.',
    '**Firmware:** C y ensamblador RISC-V con ESP-IDF v6.1 y FreeRTOS; pila BLE NimBLE; esptool para la carga inicial.',
    '**App:** Java y Android SDK (Gradle 9.3.1), probada en un Xiaomi 12 Lite con Android 14.',
    '**Pruebas y análisis:** pruebas automatizadas en C, Python (pyserial, bleak, matplotlib, Pillow), adb, KiCad para la PCB, GoPro con telemetría GPMF y ffmpeg.',
    '**Apoyo de inteligencia artificial:** la usamos para investigar, depurar y redactar; revisamos el código, lo probamos en el hardware y tomamos las decisiones de diseño.',
]))
a(('h2', 'Variables e indicadores'))
a(('table', [
    ['Variable', 'Tipo', 'Indicador', 'Cómo se mide'],
    ['Tipo de movimiento (caída, rodar, giro de muñeca, quitarse el casco, tope, etc.)', 'Independiente', 'Etiqueta de cada evento', 'Protocolo de sesión y video'],
    ['Regla de decisión del detector', 'Independiente', 'Versión del firmware', 'FW 10, 11 y moto-12'],
    ['Montaje', 'Independiente', 'En la mano, en el casco, en moto', 'Sesión de prueba'],
    ['Clasificación del detector', 'Dependiente', 'Eventos clasificados correctamente / total', 'Mensaje F: de cada evaluación'],
    ['Falsas alarmas en conducción', 'Dependiente', 'Prealertas por minuto de recorrido', 'Bitácora de la app y video GoPro'],
    ['Calidad de la adquisición', 'Dependiente', '% de lecturas perdidas, reinicios del sensor', 'Reporte de salud Q: cada 5 s'],
    ['Tiempo de aviso', 'Dependiente', 's entre vencer la prealerta y enviar SMS y llamada', 'Bitácora con milisegundos'],
    ['Costo de la rutina crítica', 'Dependiente', 'Ciclos de reloj por llamada (asm frente a C)', 'Contador de ciclos en la placa'],
    ['Actualización OTA', 'Dependiente', 'Duración y resultado de la verificación', 'Bitácora y registro serie'],
], None))

# ---------------- h) Desarrollo experimental ----------------
a(('h1', 'Desarrollo experimental'))
a(('h2', 'Fase 2: interfaz I2C y adquisición de datos'))
a(('p', 'Montamos la ESP32-C3 y el GY-521 en protoboard (3V3 a VCC, GND, GPIO4 a SDA, GPIO5 a SCL y AD0 a tierra). El firmware busca el sensor, verifica su identidad y comprueba cada registro escrito leyéndolo de vuelta. Leemos aceleración y giro en tres ejes, convertimos a unidades físicas y aplicamos una media móvil exponencial (y[n] = 0.2·x[n] + 0.8·y[n−1]) solo para visualizar. En una captura de reposo de 29.9 s (1497 muestras) obtuvimos intervalos de 20 ms sin huecos y una magnitud mediana de 1.025 g; el filtro redujo la desviación estándar de cada eje entre 19 % y 74 %. Verificamos el signo de los ejes en seis orientaciones.'))
a(('img', 'fig05_fase2_montaje_esp32.png', 220))
a(fig('f2m', 'Montaje de la fase 2 en protoboard.'))
a(('img', 'fig08_fase2_reposo_ema.png', 440))
a(fig('f2r', 'Reposo: aceleración X y giro Y con y sin filtro EMA (fase 2).'))
a(('img', 'fig09_fase2_seis_orientaciones.png', 440))
a(fig('f2o', 'Verificación de ejes y signos en seis orientaciones (fase 2).'))
a(('h2', 'Fase 3: algoritmo de detección y comunicación BLE'))
a(('p', 'Separamos el detector (sidam_detector.c) de la comunicación para poder probarlo con señales conocidas. La placa controla los estados de vigilancia, prealerta de 15 s, cancelación y alerta; el teléfono solo muestra el estado y pide la cancelación. Definimos un servicio GATT propio con características de estado, comandos y detector, y un protocolo de mensajes cortos (por ejemplo, D:4:PRE:15 indica evento del detector número 4 en prealerta con 15 s restantes). Probamos el enlace con nRF Connect, una secuencia sintética procesada por el mismo detector y un ensayo físico con umbrales reducidos.'))
a(('img', 'fig11_fase3_prealerta_ble.png', 360))
a(fig('f3b', 'Prealerta y alerta recibidas por BLE en nRF Connect (fase 3).'))
a(('img', 'fig12_fase3_app_anterior_prealerta.jpg', 170))
a(fig('f3a', 'App de la fase 3 durante un ensayo en protoboard: prealerta con cuenta regresiva.'))
a(('h2', 'Fase 4: hardware, PCB y carcasa'))
a(('p', 'Diseñamos en KiCad una PCB de una cara de 60 × 34 mm para la ESP32-C3, el GY-521 y el TP4056, la fresamos por CNC y soldamos los módulos. La batería alimenta la placa a través del interruptor; el TP4056 la carga por USB-C. Diseñamos la carcasa con espacio para la batería, el interruptor, el botón de cancelación (GPIO10) y el acceso al puerto USB, y la imprimimos en 3D: primero una carcasa de prueba y después la definitiva, con la tapa y el botón corregidos. En la base va una montura tipo GoPro para fijarla al casco. Aprendimos que el interruptor y el USB no deben usarse a la vez, porque la salida del TP4056 alimenta directamente la entrada de 5 V de la placa.'))
a(('img', 'fig13_pcb_diseno.png', 300))
a(fig('pcb', 'Diseño de la PCB SIDAM v1.1 (60 × 34 mm).'))
a(('img', 'fig15_soldadura_pcb.jpg', 260))
a(fig('sold', 'Soldadura de los módulos en la PCB fresada.'))
a(('img', 'fig17_render_ensamble.png', 360))
a(fig('rend', 'Render del ensamble: PCB, batería, botón e interruptor.'))
a(('img', 'fig19_carcasa_interior.jpg', 300))
a(fig('cint', 'Electrónica dentro de la carcasa impresa.'))
a(('img', 'fig02_producto_terminado_vistas.jpg', 460))
a(fig('prod', 'Producto terminado: tapa, interruptor, puerto USB-C y montura tipo GoPro.'))
a(('h2', 'Fase 4: firmware final'))
a(('h3', 'Adquisición robusta'))
a(('p', 'El firmware arranca Bluetooth antes que el sensor, para que la placa siga accesible aunque el sensor falle. Si una lectura I2C falla, se recupera el bus con pulsos de reloj y una condición de paro, se reintenta la escritura de registros hasta tres veces y un vigilante comprueba la configuración del sensor cada segundo. Cada 5 s la placa publica por BLE un reporte de salud con el porcentaje de lecturas perdidas, los reinicios del sensor y la magnitud media de aceleración y giro. El sesgo del giroscopio se guarda en memoria no volátil y se refina solo cuando el casco queda quieto unos 2 s, sin pedir al usuario que lo deje inmóvil al activar.'))
a(('h3', 'Rutina en ensamblador RISC-V'))
a(('p', 'Cada lectura del sensor llega como 14 bytes: aceleración X, Y, Z, temperatura y giro X, Y, Z, cada valor en dos bytes con el más significativo primero. La función sidam_imu_unpack, escrita en ensamblador RISC-V (firmware/main/sidam_imu_unpack.S), convierte esos bytes en seis enteros de 16 bits con signo, omite la temperatura y calcula al mismo tiempo ax² + ay² + az² con la instrucción mul de la extensión M. Para conservar el signo, desplaza el byte alto 24 bits a la izquierda y lo regresa 16 con un desplazamiento aritmético. Si la suma resulta cero, la lectura es inválida, porque un sensor real siempre mide al menos la gravedad; así descartamos en una sola comparación una lectura I2C con el bus en ceros. Solo usa registros temporales y de argumento, sin tocar la pila.'))
a(('code', 'sidam_imu_unpack:\n    li      t3, 0               # suma de cuadrados\n    li      t4, 0               # eje actual (0..6)\n    li      t5, 7               # ejes en la rafaga\n    li      t6, 3               # eje de temperatura\n.Leje:\n    beq     t4, t6, .Lsiguiente # se omite la temperatura\n    lbu     t0, 0(a0)           # byte alto\n    lbu     t1, 1(a0)           # byte bajo\n    slli    t0, t0, 24\n    srai    t0, t0, 16          # (int8)alto << 8, con signo\n    or      t0, t0, t1          # valor de 16 bits con signo\n    sh      t0, 0(a1)           # out[k] = valor\n    addi    a1, a1, 2\n    bge     t4, t6, .Lsiguiente # giroscopio: sin cuadrado\n    mul     t2, t0, t0\n    add     t3, t3, t2          # ax^2 + ay^2 + az^2\n.Lsiguiente:\n    addi    a0, a0, 2\n    addi    t4, t4, 1\n    blt     t4, t5, .Leje\n    mv      a0, t3\n    ret'))
a(('caption', 'Listado 1. Ciclo principal de sidam_imu_unpack (RV32IMC).'))
a(('p', 'Al arrancar, el firmware compara la rutina con una versión de referencia en C sobre varios vectores de prueba y mide los ciclos de reloj de 1000 llamadas de cada una. Si los resultados no coincidieran, el programa usa la versión en C. En la placa, la rutina tarda 141 ciclos por llamada frente a 223 de la versión en C.'))
a(('img', 'fig21_ensamblador_vs_c.png', 380))
a(fig('asm', 'Ciclos por llamada de la rutina en ensamblador y de la referencia en C, medidos en la ESP32-C3.'))
a(('h3', 'Detector por puntaje'))
a(('p', 'Al superar 3 g, el detector abre un candidato y durante 1.5 s registra el pico de aceleración, el giro y si hubo caída libre antes del impacto. Después evalúa en cuanto el casco se calma o, a más tardar, 6 s después del impacto. Cada señal suma puntos y la prealerta requiere 5 puntos y además una consecuencia física.'))
a(('table', [
    ['Señal', 'Puntos'],
    ['Impacto de al menos 3 g (base)', '2'],
    ['Impacto fuerte (≥ 8 g o acelerómetro saturado)', '+1'],
    ['Impacto sostenido (≥ 3 muestras)', '+1'],
    ['Giro de al menos 120 °/s durante el impacto', '+1'],
    ['Giro alto (≥ 300 °/s)', '+1'],
    ['Caída libre previa (< 0.5 g durante 100 ms)', '+1'],
    ['Cambio de orientación ≥ 45° (o ≥ 25°)', '+2 (o +1)'],
    ['Quietud y calma posteriores', '+1 cada una'],
    ['Prealerta', '≥ 5 y consecuencia física'],
], None))
a(('p', '**Consecuencia física:** golpe de al menos 8 g, caída libre seguida de un golpe de al menos 6 g, o inclinación final de al menos 40° con giro de al menos 300 °/s. Esta regla se agregó y ajustó con las pruebas físicas, como se describe en Resultados.'))
a(('h3', 'Bluetooth, botón y actualización OTA'))
a(('p', 'El casco se empareja desde los ajustes de Bluetooth del teléfono (Just Works con Secure Connections); las llaves se guardan en la memoria no volátil y las características exigen enlace cifrado. El botón en GPIO10 cancela la prealerta o finaliza la alerta. Para la OTA agregamos tres características: control (BEGIN, END, ABORT), datos (bloques de 253 bytes) y versión. Antes de escribir, el casco revisa que la imagen sea de un ESP32-C3 y del proyecto SIDAM; al terminar verifica la imagen completa con SHA-256 y solo entonces cambia la partición de arranque. La versión nueva se confirma 10 s después de que Bluetooth funciona; si se reinicia antes, el casco regresa a la anterior. La nueva tabla de particiones conserva la memoria del emparejamiento y del sesgo.'))
a(('h2', 'Fase 4: aplicación Android'))
a(('p', 'Rediseñamos la app con la identidad de SIDAM: fondo oscuro, el amarillo del logo como acento y el rojo reservado para la emergencia. Un servicio en primer plano se reconecta solo con el casco emparejado, arranca con el teléfono y funciona con la app cerrada. La pantalla de prealerta muestra un anillo con la cuenta regresiva y un botón ancho «Estoy bien»; el teléfono enciende la pantalla y la muestra sobre el bloqueo. Una voz dice «Parece que has tenido un accidente. Si es una falsa alarma, presiona el botón del casco para desactivar la alerta»; con intercomunicador conectado sale por el canal de navegación, al volumen de la música.'))
a(('p', 'Si la prealerta vence, la app envía un SMS con un enlace de Google Maps a la ubicación y llama al contacto de confianza. Por decisión del equipo, la app nunca marca al 911 por sí sola: rechaza los números de emergencia como contacto y la pantalla de alerta ofrece a los testigos un botón que abre el marcador con el 911 escrito, que solo marca si una persona lo confirma. Sin contacto registrado, la voz pide ayuda a quien esté cerca. La app también guarda una bitácora en archivo, muestra la salud del sensor y permite actualizar el firmware del casco.'))
a(('table', [
    ['img:fig22_app_inicio.jpg', 'img:fig23_app_prealerta.jpg', 'img:fig28_alerta_activa.jpg'],
    ['Inicio: casco conectado', 'Prealerta con cuenta regresiva', 'Alerta activa: SMS y llamada'],
], None))
a(fig('app', 'Pantallas principales de la app SIDAM 1.0.'))
a(('h2', 'Protocolo de pruebas físicas'))
a(('numbers', [
    '**En la mano** (1-dic): caídas de 1 m sobre la cama, rodar, giros rápidos de muñeca, golpecito y asentar en la mesa.',
    '**Montado en el casco** (1-dic): ponerse y quitarse el casco, movimientos de cabeza, golpecito, dejarlo en la mesa, caída de 1 m del casco vacío sobre la cama y rodarlo.',
    '**Recorrido en motocicleta** (2-dic, 26 min): conducción normal con arranques, frenadas, topes, baches y curvas, grabada con una GoPro en el pecho cuya telemetría (acelerómetro, giroscopio y GPS) sirvió de referencia.',
    '**Aviso al contacto** (2-dic, con el equipo): SMS de prueba, prealerta simulada sin cancelar con la pantalla apagada, y prueba con el aviso desactivado.',
    '**OTA** (1 y 2-dic): actualización a una versión de prueba y a la versión final.',
]))
a(('p', 'Por seguridad, ninguna caída se simuló en movimiento ni con una persona dentro del casco, y todas se hicieron sobre superficies blandas.'))

# ---------------- i) Resultados ----------------
a(('h1', 'Resultados'))
a(('h2', 'Calibración del detector'))
a(('p', 'En la primera sesión en la mano, el detector disparó con las dos caídas y las dos rodadas, pero también con tres giros rápidos de muñeca: el giro llegaba al límite del sensor sin que hubiera choque. Agregamos el requisito de consecuencia y dejamos de contar la saturación del giroscopio como golpe fuerte. Ya montado en el casco, quitarse el casco disparó una alerta: lo dejó inclinado 59°, pero con un giro de solo 125 °/s, mientras que la rodada giró a 806 °/s. Por eso la inclinación solo cuenta con giro alto, y bajamos su umbral de 45° a 40° para dar margen a la rodada (46°).'))
a(('table', [
    ['Sesión', 'Movimiento', 'Pico', 'Giro máx.', 'Inclinación', 'Antes', 'Final'],
    ['Mano', 'Caída de 1 m', '21.0 g', '1650 °/s', '14°', 'dispara', 'dispara'],
    ['Mano', 'Rodar', '6.9 g', '2169 °/s', '165°', 'dispara', 'dispara'],
    ['Mano', 'Giro de muñeca (3 casos)', '3.1–4.2 g', '474–2129 °/s', '2–36°', 'dispara (falso)', 'no'],
    ['Mano', 'Golpecito / mesa', '3.4–5.8 g', '139–149 °/s', '7–17°', 'no', 'no'],
    ['Casco', 'Ponerse / quitarse', '3.2 g', '125 °/s', '59°', 'dispara (falso)', 'no'],
    ['Casco', 'Cabeza, golpecito, mesa', '3.1–4.9 g', '95–448 °/s', '0–17°', 'no', 'no'],
    ['Casco', 'Caída de 1 m', '10.6 g', '565 °/s', '117°', 'dispara', 'dispara'],
    ['Casco', 'Rodar', '3.7 g', '806 °/s', '46°', 'dispara', 'dispara'],
], None))
a(('caption', 'Tabla de eventos de las sesiones de calibración (valores reportados por el casco en el mensaje F:).'))
a(('img', 'fig33_calibracion_sesiones.png', 420))
a(fig('cal', 'Clasificación correcta por sesión con la regla anterior y con la regla final.'))
a(('h2', 'Recorrido en motocicleta'))
a(('table', [
    ['Indicador', 'Resultado'],
    ['Tiempo con el detector activo', '26 min (08:59 a 09:25)'],
    ['Reportes de salud del sensor', '312, con 0 % de lecturas perdidas y 0 reinicios'],
    ['Desconexiones BLE', '0'],
    ['Candidatos evaluados (topes, baches, frenadas)', '15'],
    ['Falsas alarmas con el firmware del recorrido', '1 (tope a las 09:12:31), cancelada con el botón en 8.7 s'],
    ['Falsas alarmas con el firmware final (moto-12)', '0 de 15'],
    ['Velocidad máxima y media en movimiento (GPS)', '60 km/h y 26 km/h'],
], None))
a(('p', 'La falsa alarma ocurrió cuando un tope dejó el casco un instante casi sin gravedad y enseguida produjo un golpe de 3.4 g. La caída libre contaba como consecuencia sin importar la fuerza del golpe posterior. En el firmware final, la caída libre solo cuenta si el golpe siguiente es de al menos 6 g: las caídas reales que medimos dieron entre 10.6 y 22 g, y los topes con caída libre, entre 3.4 y 4.0 g. Actualizamos el casco por OTA con esta corrección.'))
a(('img', 'fig34_recorrido_moto_linea_tiempo.png', 470))
a(fig('moto', 'Recorrido en moto: aceleración y velocidad medidas por la GoPro y candidatos evaluados por SIDAM.'))
a(('p', 'La hora UTC del GPS de la GoPro nos permitió sincronizar el video con la bitácora del teléfono con una dispersión de 2 s. Generamos un video del recorrido con un panel que muestra la velocidad, la aceleración y el giro de la GoPro junto con lo que decidía SIDAM en cada momento, sin mostrar coordenadas.'))
a(('img', 'fig35_video_falsa_alarma.jpg', 440))
a(fig('vfa', 'Cuadro del video con telemetría en la falsa alarma: el pico del tope en la gráfica y la prealerta en curso.'))
a(('img', 'fig38_picos_sidam_vs_gopro.png', 300))
a(fig('pic', 'Pico de aceleración de cada candidato medido por SIDAM y por la GoPro. En la falsa alarma ambos midieron un golpe moderado (3.4 y 3.5 g).'))
a(('h2', 'Aviso al contacto de confianza'))
a(('table', [
    ['Hora (teléfono)', 'Evento'],
    ['12:23:40', 'SMS de prueba enviado y recibido por el contacto'],
    ['12:24:44.6', 'Prealerta simulada'],
    ['12:24:59.7', 'Vence el plazo de 15 s: alerta activa'],
    ['12:25:04.4', 'SMS con ubicación enviado y llamada iniciada (4.7 s después del vencimiento)'],
    ['12:25:44', 'Alerta finalizada'],
], None))
a(('p', 'El SMS llegó con un enlace a la ubicación correcta con una precisión de ±42 m y la llamada entró al teléfono del contacto. La entrega del SMS tardó cerca de tres minutos por la red de telefonía; la app lo envió a tiempo.'))
a(('table', [
    ['img:fig30_llamada_saliente.jpg', 'img:fig29_sms_recibido_mapa.jpg', 'img:fig32_contacto_configurado.jpg'],
    ['Llamada automática', 'SMS recibido con la ubicación', 'Contacto configurado'],
], None))
a(fig('sms', 'Prueba del aviso al contacto de confianza (número del contacto oculto).'))
a(('h2', 'Actualización OTA'))
a(('p', 'La primera actualización envió 568 672 bytes en 79 s (unos 7 KB/s). El casco validó el encabezado y el proyecto, verificó la imagen completa, se reinició en la otra partición y se reconectó solo en 7 s; el registro serie confirma que la versión nueva se marcó como buena a los 10 s. Después usamos la OTA para cargar la corrección del tope sin abrir la carcasa.'))
a(('table', [
    ['img:fig25_app_selector_firmware.jpg', 'img:fig26_ota_40pct.jpg', 'img:fig27_ota_actualizado.jpg'],
    ['Selección del archivo', 'Envío en curso', 'Versión nueva confirmada'],
], None))
a(fig('ota', 'Actualización del firmware por Bluetooth desde la app.'))
a(('h2', 'Costo del prototipo'))
a(('table', [
    ['Imagen', 'Concepto', 'Detalle', 'Pagado (MXN)', 'Por casco (MXN)'],
    ['img:c01_esp32c3.jpg', 'ESP32-C3 SuperMini', '1 pieza', '88.95', '88.95'],
    ['img:c02_tp4056.jpg', 'Módulo de carga TP4056 USB-C', 'Paquete de 10', '87.99', '8.80'],
    ['img:c03_gy521.jpg', 'GY-521 (MPU6500)', 'Paquete de 5', '268.00', '53.60'],
    ['img:c04_bateria.jpg', 'Batería LiPo de 400 mAh', '1 pieza', '84.16', '84.16'],
    ['img:c05_boton_steren.jpg', 'Micro switch de push (botón)', 'Steren AU-1013', '2.00', '2.00'],
    ['img:c06_switch_steren.jpg', 'Switch de balancín 1P1T', 'Steren BTS-09', '9.00', '9.00'],
    ['img:c07_cableado.jpg', 'Cable rojo y negro', '1 m de cada uno; se usaron unos 4 cm', '8.00', '0.32'],
    ['img:c08_carcasa.jpg', 'Carcasa impresa en 3D', 'Definitiva', '130.00', '130.00'],
    ['img:c09_carcasa_prueba.jpg', 'Carcasa de prueba', 'Impresión de ajuste', '40.00', '—'],
    ['img:c10_tapa_boton.jpg', 'Tapa y botón corregidos', 'Reimpresión', '50.00', '50.00'],
    ['img:c11_bases_gopro.jpg', 'Kit de bases tipo GoPro', 'Kit completo', '143.00', '143.00'],
    ['img:c12_tornillo_m4.jpg', 'Tornillos', 'M4×8 (PCB), M4×16 (tapa), M2×12 (base)', '≈ 15.00', '≈ 15.00'],
    ['img:c13_inserto_laton.jpg', 'Insertos de latón', 'M2×4×3.5 (base de la moto)', '≈ 5.00', '≈ 5.00'],
    ['', '**Total**', '', '**≈ 931.10**', '**≈ 589.83**'],
], [62, 120, 130, 70, 70]))
a(('caption', 'Tabla de costos. Electrónica: capturas de compra del 2 de octubre; botón y switch: precios publicados por Steren el 2 de diciembre de 2026; tornillería: costo aproximado (≈ $20 en total). Imágenes de tornillo e inserto: Wikimedia Commons (Afrank99, CC BY-SA 3.0; Dhruvvasoya91, CC BY-SA 4.0); botón y switch: Steren; las demás son fotos o capturas propias.'))
a(('img', 'fig39_costos_por_concepto.png', 420))
a(fig('cost', 'Costo pagado durante el desarrollo y costo por unidad reproducida, por concepto.'))

# ---------------- j) Discusion ----------------
a(('h1', 'Discusión'))
a(('h2', 'Comparación con los resultados esperados'))
a(('table', [
    ['Resultado esperado (anteproyecto)', 'Resultado obtenido'],
    ['Detección y envío de la alerta en menos de 3 s', 'La decisión ocurre entre 1.5 y 6 s después del impacto. El envío espera la ventana de cancelación de 15 s a propósito, y sale 4.7 s después de vencer.'],
    ['Falsos positivos controlados', '0 de 15 candidatos del recorrido con el firmware final; la única falsa alarma del recorrido se canceló con el botón y se corrigió.'],
    ['BLE estable hasta 10 m', '0 desconexiones en 26 min con el teléfono en la moto; no medimos el alcance máximo.'],
    ['Cancelación manual en 15 s', 'Cancelación con el botón del casco o en la app, confirmada por la placa.'],
    ['Prototipo autónomo sobre un casco', 'Montado con base tipo GoPro, alimentado por batería y funcionando con la app cerrada.'],
], None))
a(('h2', 'Comparación con otras aproximaciones'))
a(('p', 'Igual que los algoritmos de umbral de la literatura (Bourke et al., 2007), partimos de la magnitud de la aceleración, pero un umbral aislado disparaba con baches y golpecitos. La patente de Livall exige caída libre, colisión y quietud (Livall, 2021); nosotros encontramos que la quietud no sirve en moto, porque tras una caída el casco puede seguir rodando o alguien puede levantarlo, y que la caída libre por sí sola aparece en los topes. Como Cardo, usamos una cuenta regresiva cancelable con aviso al contacto; a diferencia de Cardo, nuestro algoritmo y su calibración están documentados y medidos. Con respecto a nuestra fase 3, pasamos de un umbral con reposo obligatorio a un puntaje con consecuencia física, y de una app en primer plano a un servicio que funciona con el teléfono bloqueado.'))
a(('h2', 'Limitaciones'))
a(('bullets', [
    'Las caídas se probaron con el casco vacío sobre superficies blandas; no reproducen un choque real ni la masa de una cabeza dentro del casco.',
    'El recorrido fue uno solo, de 26 minutos y por debajo de 60 km/h; hacen falta más recorridos, otras motos y otros caminos para estimar una tasa de falsas alarmas.',
    'No medimos la autonomía de la batería, el alcance máximo del enlace BLE ni el comportamiento con lluvia.',
    'El aviso depende del teléfono: si está apagado, sin señal o se daña en el accidente, no hay SMS ni llamada.',
    'La detección de caída libre necesita al menos 100 ms con menos de 0.5 g, por lo que una caída muy corta puede no registrarla.',
    'Los umbrales se calibraron con 31 eventos; no son valores validados estadísticamente.',
]))
a(('h2', 'Mejoras'))
a(('bullets', [
    'Repetir el recorrido varias veces y con distintos conductores para medir la tasa de falsas alarmas por hora.',
    'Medir la autonomía y agregar un modo de bajo consumo cuando la moto está detenida.',
    'Registrar en el casco una ventana de datos crudos alrededor de cada candidato para analizar los casos dudosos.',
    'Agregar una alerta local (zumbador y luz) para cuando el teléfono no responde.',
    'Enviar los datos del evento al contacto en un enlace con más detalle que el SMS.',
]))

# ---------------- k) Conclusiones ----------------
a(('h1', 'Conclusiones'))
a(('p', 'Respondimos la pregunta central para las condiciones que probamos: un dispositivo de bajo costo en el casco puede distinguir una caída de los movimientos de conducción y avisar a un contacto con su ubicación. La hipótesis se cumplió en lo medido: con la regla final, el detector clasifica correctamente los 31 eventos de las tres sesiones, no genera falsas alarmas con los 15 candidatos del recorrido y avisa al contacto 4.7 s después de vencer la prealerta. La falsa alarma del tope demostró que la caída libre por sí sola no basta como consecuencia, y la corregimos con datos medidos.'))
a(('p', 'Cumplimos los objetivos específicos: la interfaz I2C con recuperación de fallas, la rutina en ensamblador RISC-V con una ganancia medida del 37 %, el detector calibrado, el servicio BLE cifrado con prealerta, botón y OTA, la app que funciona con el teléfono bloqueado y avisa por SMS y llamada, y la integración en una carcasa con batería montada en el casco. La telemetría de la GoPro resultó útil como referencia independiente: confirmó que el golpe que causó la falsa alarma fue un tope moderado y no un error del sensor.'))
a(('p', 'Como sistema de seguridad, el prototipo todavía necesita más recorridos de prueba, mediciones de autonomía y alcance, y un respaldo para cuando el teléfono no responde. Como proyecto de Lenguajes de Interfaz, integra en un solo producto la comunicación con registros del sensor, el ensamblador justificado por medición, un protocolo inalámbrico propio y una interfaz de usuario probada en condiciones reales.'))

# ---------------- l) Referencias ----------------
a(('h1', 'Referencias'))
REFS = [
    'Android Developers. (s. f.-a). Connect to a GATT server. https://developer.android.com/develop/connectivity/bluetooth/ble/connect-gatt-server',
    'Android Developers. (s. f.-b). Bluetooth permissions. https://developer.android.com/develop/connectivity/bluetooth/bt-permissions',
    'Android Developers. (s. f.-c). Manage audio focus. https://developer.android.com/media/optimize/audio-focus',
    'Android Developers. (s. f.-d). Foreground services overview. https://developer.android.com/develop/background-work/services/fgs',
    'Android Developers. (s. f.-e). TextToSpeech. https://developer.android.com/reference/android/speech/tts/TextToSpeech',
    'Android Developers. (s. f.-f). SmsManager. https://developer.android.com/reference/android/telephony/SmsManager',
    'Android Developers. (s. f.-g). TelecomManager. https://developer.android.com/reference/android/telecom/TelecomManager',
    'Bourke, A. K., O’Brien, J. V., y Lyons, G. M. (2007). Evaluation of a threshold-based tri-axial accelerometer fall detection algorithm. Gait & Posture, 26(2), 194–199. https://doi.org/10.1016/j.gaitpost.2006.09.012',
    'Bourke, A. K., y Lyons, G. M. (2008). A threshold-based fall-detection algorithm using a bi-axial gyroscope sensor. Medical Engineering & Physics, 30(1), 84–90. https://doi.org/10.1016/j.medengphy.2006.12.001',
    'Cardo Systems. (s. f.). Cardo Systems. https://www.cardosystems.com',
    'Equipo SIDAM. (2026). SIDAM: firmware, aplicación Android, herramientas y evidencias [Código fuente y conjunto de datos]. GitHub. https://github.com/Julian-Darkstar/sidam',
    'Espressif Systems. (s. f.-a). ESP32-C3 series datasheet. https://documentation.espressif.com/esp32-c3_datasheet_en.html',
    'Espressif Systems. (s. f.-b). Inter-Integrated Circuit (I2C): ESP32-C3. ESP-IDF Programming Guide. https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/i2c.html',
    'Espressif Systems. (s. f.-d). Bluetooth LE overview for ESP32-C3. ESP-IDF Programming Guide. https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/ble/overview.html',
    'Espressif Systems. (s. f.-e). Over the Air Updates (OTA). ESP-IDF Programming Guide. https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-reference/system/ota.html',
    'Gómez, C., Oller, J., y Paradells, J. (2012). Overview and evaluation of Bluetooth low energy: An emerging low-power wireless technology. Sensors, 12(9), 11734–11753. https://doi.org/10.3390/s120911734',
    'GoPro. (s. f.). GPMF parser: GoPro Metadata Format [Software]. GitHub. https://github.com/gopro/gpmf-parser',
    'Instituto Nacional de Estadística y Geografía. (s. f.). Accidentes de Tránsito Terrestre en Zonas Urbanas y Suburbanas (ATUS). https://www.inegi.org.mx/programas/accidentes/',
    'Livall Tech. (2021). Smart helmet and method for detecting fall (Patente US10897947B2). https://patents.google.com/patent/US10897947B2',
    'NXP Semiconductors. (2021, 1 de octubre). I2C-bus specification and user manual (UM10204, Rev. 7.0). https://cache.nxp.com/docs/en/user-guide/UM10204.pdf',
    'Organización Mundial de la Salud. (2023, 13 de diciembre). Despite notable progress, road safety remains urgent global issue. https://www.who.int/news/item/13-12-2023-despite-notable-progress-road-safety-remains-urgent-global-issue',
    'Organización Mundial de la Salud. (2026, 20 de julio). Road traffic injuries. https://www.who.int/news-room/fact-sheets/detail/road-traffic-injuries',
    'Sucerquia, A., López, J. D., y Vargas-Bonilla, J. F. (2017). SisFall: A fall and movement dataset. Sensors, 17(1), artículo 198. https://doi.org/10.3390/s17010198',
    'TDK InvenSense. (s. f.). MPU-6500 register map and descriptions (RM-MPU-6500A-00). https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6500-Register-Map2.pdf',
    'Waterman, A., y Asanović, K. (Eds.). (2019). The RISC-V instruction set manual, Volume I: Unprivileged ISA (Document Version 20191213). RISC-V International. https://riscv.org/technical/specifications/',
    'Wikimedia Commons. (s. f.). M4 Inbusschraube focusstacked [Fotografía de Afrank99, CC BY-SA 3.0]; Press-in Insert [Imagen de Dhruvvasoya91, CC BY-SA 4.0]. https://commons.wikimedia.org',
]
for r in REFS:
    a(('ref', r))

# ---------------- Anexo ----------------
a(('h1', 'Anexo. Problemas encontrados y soluciones'))
a(('table', [
    ['Problema', 'Causa', 'Solución'],
    ['La placa no arrancaba (25-nov)', 'Un puente de soldadura en GPIO8, pin que interviene en el arranque', 'Se retiró el puente y se documentó qué pines evitar'],
    ['El giro marcaba 13 °/s en reposo tras resoldar', 'Sesgo propio del sensor', 'Sesgo guardado en memoria y refinado solo con el casco quieto'],
    ['Saturación del sensor en impactos', 'Rangos de ±8 g y ±1000 °/s', 'Rangos máximos de ±16 g y ±2000 °/s'],
    ['Lecturas corruptas o congeladas (1-dic)', 'Alimentación del GY-521 intermitente (0 V en VCC)', 'Reparación de la alimentación; recuperación del bus, vigilante y reporte de salud en el firmware'],
    ['Falsas alarmas: muñeca, quitarse el casco, tope', 'Reglas sin consecuencia física', 'Requisito de consecuencia, calibrado con mediciones (ver Resultados)'],
    ['Faltaba el JDK para compilar la app', 'Entorno de desarrollo', 'Se usó el JBR de Android Studio con Gradle 9.3.1'],
    ['La voz se escuchaba baja en el intercomunicador', 'Canal de alarma con volumen propio', 'Con audio Bluetooth la voz usa el canal de navegación'],
    ['Abrir la carcasa para cada actualización', 'Carga solo por USB', 'Actualización del firmware por Bluetooth (OTA)'],
], None))
