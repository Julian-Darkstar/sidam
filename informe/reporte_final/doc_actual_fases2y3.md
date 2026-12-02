# **Tecnológico Nacional de México en Celaya**
# **Lenguajes de Interfaz **
# **\[image\]**
Imagen conceptual de nuestro objetivo final; mostramos el montaje real de fase 2 en la figura F2-1.
# **SIDAM Informe de avance Fases 2 y 3  
 INTEGRANTES DEL EQUIPO:**
# **Godínez Ramírez Nicolás  
 Jiménez Cortés Julián Moisés  
 León Hurtado Arturo  
 López Gómez Ismael  
 Rivera Torres Juan Ángel  **
# **Maestro / Docente: Carlos Gerardo Euresty Uribe  
 19 de noviembre de 2026  
**
# **Resumen ejecutivo educativo**
## **Tema**
Con SIDAM proponemos un sensor de movimiento acoplable a un casco, con una futura alerta por Bluetooth de bajo consumo (BLE). En esta entrega conectamos el sensor a la placa mediante I2C, un enlace de dos cables, y mostramos en la computadora tres medidas de aceleración y tres de giro. Aún no implementamos detección de accidentes ni envío de alertas.
## **Problema**
Los siniestros de motocicleta nos motivaron a investigar medios de aviso oportuno, especialmente cuando el conductor no puede pedir ayuda. Desarrollamos un prototipo educativo de adquisición inercial de bajo costo; todavía no evaluamos su detección de accidentes ni su efecto sobre el tiempo de atención.
## **Objetivo**
Diseñar y programar un prototipo que comunique la placa ESP32 con un sensor de movimiento (IMU) mediante I2C, estudie patrones de accidente y, en una fase posterior, transmita una alerta por Bluetooth de bajo consumo (BLE) a una aplicación móvil.
## **Metodología**
Desarrollamos el proyecto mediante prototipado iterativo de sistemas embebidos, organizado en cuatro etapas: (1) validación de hardware y comunicación, (2) adquisición y acondicionamiento de señales, (3) lógica de decisión y enlace inalámbrico, y (4) integración física y pruebas. Nos planteamos cerrar cada etapa con una prueba funcional y corregir los errores de interfaz antes de continuar. En este informe presentamos lo realizado durante la fase 2.
En nuestro flujo de trabajo incorporamos herramientas de inteligencia artificial como apoyo puntual y mantenemos nuestro criterio para tomar las decisiones:
  - Investigación y marco teórico: utilizamos IA para apoyar la búsqueda y síntesis de literatura técnica, y contrastamos la información que incorporamos con las fuentes oficiales citadas.
  - Generación y depuración de código: utilizamos apoyo de IA para preparar fragmentos de adquisición y procesamiento; revisamos el código, lo probamos en el hardware y lo ajustamos según los resultados.
  - Documentación técnica: utilizamos IA para apoyar la estructura y redacción a partir de nuestro trabajo técnico, y revisamos el contenido y las evidencias antes de integrarlos al informe.
  - Depuración de umbrales: prevemos utilizar análisis exploratorio como apoyo en fases posteriores para proponer rangos que validaremos experimentalmente. En fase 2 todavía no calibramos umbrales de detección de accidentes.
Asumimos la responsabilidad de las decisiones de diseño, la validación experimental y la integridad del código. Utilizamos IA como apoyo, no como fuente única de información; comprobamos el comportamiento del sistema mediante pruebas reales.
## **Resultados esperados**
Detección y envío de la alerta en menos de 3 segundos tras el impacto, tasa de falsos positivos controlada en movimientos cotidianos, comunicación BLE estable hasta 10 metros, cancelación manual funcional en 15 segundos y un prototipo ensamblado y operando de forma autónoma sobre un casco de prueba.
## **Estado de avance y fecha de elaboración**
En este avance verificamos la cadena sensor → microcontrolador → puerto serial → gráfica. Realizamos las pruebas de adquisición, filtrado y orientación el 15 de octubre de 2026 y revisamos el informe el 16 de octubre. Dejamos BLE, detección de accidentes y montaje definitivo en casco para las fases posteriores.
Actualización de fase 3 al 19 de noviembre de 2026. Integramos detector experimental, prealerta cancelable y enlace BLE. El ensayo físico utiliza umbrales reducidos; no validamos accidentes reales.
# **Sistema Integrado de Detección de Accidentes para Cascos de Motocicleta (SIDAM)**
## **Planteamiento del Problema**
Tomamos la seguridad vial como contexto de nuestro proyecto. La OMS estimó 1.19 millones de muertes anuales por siniestros viales en su edición de 2023; citamos esa cifra como antecedente, no como una medición propia (Organización Mundial de la Salud \[OMS\], 2023). En esta entrega evaluamos interfaces y señales inerciales, no eficacia clínica.
Consultamos el programa Accidentes de Tránsito Terrestre en Zonas Urbanas y Suburbanas como fuente oficial de contexto nacional (Instituto Nacional de Estadística y Geografía \[INEGI\], s.f.). Omitimos las cifras específicas de 2025 y sus gráficas del anteproyecto porque no identificamos la tabla de origen que permitiera verificarlas; no las sustituimos por estimaciones.
Consideramos el aviso oportuno como una motivación del proyecto: la OMS (2026) advierte sobre las consecuencias de las demoras en la atención posterior a un siniestro. Con SIDAM planteamos explorar un aviso automático, pero todavía no validamos tiempos de respuesta médica, supervivencia ni una ventana clínica universal de 60 minutos.
Proponemos investigar un módulo inercial acoplable a un casco como plataforma educativa de telemetría. En fase 2 comprobamos la adquisición de señales para sustentar el desarrollo posterior; aún debemos validar la notificación de siniestros y su utilidad práctica.
## **Objetivo**
### **Objetivo General**
Diseñar, programar e implementar un prototipo de dispositivo acoplable a un casco de motocicleta que, mediante el uso de un microcontrolador ESP32 y sensores inerciales, detecte patrones físicos de un accidente (impacto y caída) y se comunique vía Bluetooth Low Energy (BLE) con un dispositivo móvil inteligente para emitir una alerta de emergencia.
### **Objetivos Específicos (Enfocados a Lenguajes de Interfaz)**
  - Establecer la comunicación a nivel de hardware (interfaz I2C) entre el microcontrolador ESP32 y la Unidad de Medición Inercial (IMU).
  - Desarrollar un algoritmo de filtrado de datos para interpretar las variables físicas (aceleración y velocidad angular) y evitar falsos positivos.
  - Programar la interfaz de comunicación inalámbrica mediante el protocolo BLE entre el ESP32 y una aplicación móvil.
## **Justificación**
Los accidentes de motocicleta representan una de las principales causas de traumatismos graves en la vía pública. El tiempo de respuesta de los servicios de emergencia es vital y se reduce drásticamente si la víctima se encuentra inconsciente o en una zona aislada. Aunque existen dispositivos en el mercado con detección de accidentes, estos suelen ser sistemas premium de alto costo orientados a la intercomunicación grupal.
Buscamos una alternativa de bajo costo para estudiar la telemetría de emergencias, es decir, el envío de mediciones a otro dispositivo. En Lenguajes de Interfaz trabajamos la lectura del sensor, su procesamiento en C en la ESP32-C3 y la futura transmisión Bluetooth a un teléfono. En este avance probamos adquisición y envío de datos a la computadora por USB.
## **Marco Teórico**
  - **Microcontrolador ESP32-C3: usamos una placa SuperMini, una pequeña computadora que ejecuta nuestro programa y recibe las medidas del sensor. Dispone de Bluetooth de bajo consumo; en fase 2 utilizamos un cable USB para enviar las lecturas a la computadora (Espressif Systems, s.f.-a).**
\[image\]
  - **Unidad de Medición Inercial (IMU): es el sensor que reúne un acelerómetro y un giroscopio. Compramos el módulo como GY-521/MPU6050, pero su registro de identificación WHO\_AM\_I devolvió 0x70, por lo que lo tratamos como MPU6500. Al iniciar verificamos el modelo y los ajustes; leemos aceleración y velocidad de giro en los ejes X, Y y Z (TDK InvenSense, s.f.).**
\[image\]
  - **Interfaces de Comunicación Serial (I2C):** Protocolo de comunicación síncrona utilizado para conectar microcontroladores y sus periféricos de baja velocidad, crucial para la lectura continua de los sensores de movimiento.
  - **Bluetooth Low Energy (BLE):** Tecnología de red de área personal inalámbrica diseñada con un consumo de energía considerablemente reducido en comparación con el Bluetooth clásico. Es la interfaz elegida para el enlace Casco-Smartphone.
\[image\]
\[image\]
  - **Algoritmia de Detección de Caídas:** Modelos matemáticos que evalúan vectores de aceleración para identificar umbrales de impacto, seguidos de un análisis del giroscopio para confirmar una rotación inusual y un temporizador para confirmar inmovilidad.
\[image\]
## **Bases del proyecto:**
Fundamentamos el proyecto en la física del movimiento y la comunicación electrónica. Buscamos adquirir señales del casco para estudiar patrones físicos y, posteriormente, enviar una alerta al teléfono. A continuación describimos las bases científicas y tecnológicas que orientan nuestro desarrollo:
**1. La Física del Movimiento (Cinemática de un Accidente)**
La base científica de este dispositivo radica en identificar patrones de movimiento mediante una Unidad de Medición Inercial (IMU), la cual integra un acelerómetro y un giroscopio para medir la aceleración, rotación y orientación de un cuerpo en el espacio tridimensional. Los algoritmos de detección de caídas combinan la fusión de estos datos para identificar tres criterios cinemáticos secuenciales que diferencian un siniestro de una actividad normal o una vibración del camino:
  - **El impacto: un cambio brusco de movimiento puede producir un pico de aceleración. El acelerómetro registra aceleración, no fuerza directamente; por ello no calculamos la fuerza del impacto sin conocer otras variables, como la masa. En fase 2 solo ensayamos movimientos manuales.**
  - **La Rotación (Velocidad Angular):** Cuando un usuario sufre un percance, el cuerpo generalmente experimenta movimientos rápidos de torsión, perdiendo la verticalidad. El giroscopio detecta la velocidad angular de este evento, midiendo qué tan rápido y en qué dirección está rotando el cuerpo al pasar de una postura estable a una caída.
  - **La inmovilidad: después de un posible evento podríamos buscar poca variación de las lecturas y una postura estable. En reposo el acelerómetro sigue registrando la gravedad, aproximadamente 1 g en magnitud; no esperamos que los tres ejes indiquen cero. Este criterio de detección se desarrollará en una fase posterior.**
**2. La Tecnología de Sensores (Unidad de Medición Inercial - IMU)**
La IMU es un pequeño sensor fabricado con estructuras mecánicas y electrónicas microscópicas (MEMS). Mide aceleración y velocidad de giro; para estimar una orientación debemos procesar esas señales. En esta fase mostramos las mediciones, sin calcular una orientación absoluta. Sus dos sensores principales son:
  - **El acelerómetro: mide aceleración en tres direcciones perpendiculares, X, Y y Z. En reposo permite observar cómo se distribuye la gravedad entre los ejes; al moverlo registra cambios adicionales. Estas mediciones servirán para estudiar posibles impactos más adelante, pero aún no establecemos un umbral de accidente.**
  - **El giroscopio: mide la velocidad angular, es decir, qué tan rápido giramos alrededor de cada eje y en qué sentido. Sus resultados se expresan en grados por segundo. Por sí solo no entrega un ángulo ni confirma una caída; necesitaremos procesar sus datos junto con otras señales en la fase de detección.**
**3. Unidad de procesamiento central (ESP32-C3)**
Usamos la ESP32-C3, la placa que ejecuta el programa, para recibir las seis medidas del sensor y convertir los números originales a unidades físicas. Aplicamos una media móvil exponencial (EMA): un promedio que combina cada lectura con el resultado anterior para suavizar fluctuaciones. Esto no demuestra autonomía energética ni detección fiable de accidentes.
Conservamos las lecturas crudas y generamos una versión suavizada para comparar ambas señales. Cuantificamos el efecto de EMA en reposo; todavía no evaluamos su capacidad para reducir falsos positivos de accidentes.
**4. Protocolos de Interfaz y Telemetría (I2C y Bluetooth BLE)**
La viabilidad operativa del dispositivo depende de una arquitectura de comunicación robusta y eficiente, la cual se divide en dos capas fundamentales para el manejo de datos internos y externos:
  - **Interfaz I2C: usamos SDA (línea de datos) y SCL (señal de reloj) a 100 kHz. Revisamos alimentación, conexiones y resistencias que mantienen las líneas en un nivel eléctrico definido. Omitimos lecturas fallidas y examinamos los tiempos de cada muestra, sin asumir ausencia de pérdidas (NXP Semiconductors, 2021; Espressif Systems, s.f.-b).**
  - **Telemetría inalámbrica BLE: prevemos utilizarla para transmitir una alerta al teléfono en fases posteriores. Su menor consumo respecto de Bluetooth clásico motiva nuestra elección, pero no lo medimos en el prototipo (Gómez et al., 2012). En fase 2 aún no implementamos ni probamos BLE.**
## **Evidencia de compra de componentes**
Presentamos recortes de nuestras compras con el producto y su precio originales. La fecha visible es «Comprado el 2 de oct.». Transcribimos los importes tal como aparecen en la captura.
\[image\]
*Compra C-1. ESP32-C3 SuperMini: $88.95.*
\[image\]
*Compra C-2. Paquete de 10 módulos TP4056: $87.99.*
\[image\]
*Compra C-3. Paquete de 5 módulos GY-521 anunciados como MPU6050: $268.00.*
\[image\]
*Compra C-4. Batería recargable de 400 mAh: $84.16.*
**Subtotal documentado de las cuatro compras: $529.10.**
Los importes de TP4056 y GY-521 corresponden a paquetes de 10 y 5 piezas. Calculamos el subtotal con las compras mostradas, sin incluir componentes que no aparecen en la captura. Conservamos el presupuesto estimado del anteproyecto como referencia de planeación.
## **Cronograma**
Conservamos el cronograma original del semestre agosto–diciembre de 2026 y distinguimos lo planeado de lo ejecutado: obtuvimos la evidencia de fase 2 el 15 de octubre, después del cierre previsto del 9 de octubre. Registramos nuestro avance técnico sin presentar esa diferencia como una reprogramación aprobada por el docente.
|  |  |  |  |  |
| :- | :- | :- | :- | :- |
| Fase | Fechas | Actividades | Entregable / Estatus | Evaluación      |
| **Fase 1: Fundamentación y Arquitectura de Hardware** | 17 de Agosto al 11 de Septiembre | Investigación bibliográfica, adquisición de componentes (ESP32, IMU, batería LiPo), diseño del circuito y pruebas iniciales de encendido. | Estado consignado en la planeación original: concluida. Este informe no acredita aprobación académica. | Evaluación 1 (07 al 11 de septiembre) |
| **Fase 2: Interfaz I2C y Adquisición de Datos Inerciales** | 14 de Septiembre al 09 de Octubre    *(16 de sept. no laborable)* | Programación de la interfaz I2C, lectura de registros crudos del acelerómetro y giroscopio, e implementación del filtro matemático para estabilizar lecturas. | Fase actual. Código de adquisición de datos y visualización gráfica en monitor serial de los movimientos del casco. | Evaluación 2 (05 al 09 de octubre) |
| **Fase 3: Algoritmo de Detección e Interfaz BLE** | 12 de Octubre al 06 de Noviembre | Desarrollo de la lógica de detección (impacto + rotación + inmovilidad), programación de la ventana de cancelación con zumbador, y configuración de los servicios y características BLE del ESP32. | Prototipo previsto para detectar un golpe fuerte y enviar un indicador digital de alerta por Bluetooth a una aplicación de prueba en el teléfono. | Evaluación 3 (02 al 06 de noviembre) |
| **Fase 4: Integración Física, Pruebas y Cierre** | 09 de Noviembre al 04 de Diciembre    *(16 de nov. no laborable)* | Ensamblaje en una carcasa o fijación segura al casco, pruebas de campo simulando caídas para calibrar el algoritmo y evitar falsos positivos, y limpieza del código final. | Prototipo funcional montado en un casco y demostración física del sistema completo. | Evaluación 4 (30 de nov. al 04 de dic.)    *Captura de calificaciones: 07 y 08 de dic. Fin de cursos: 04 de dic.* |

## **Alcances y Limitaciones**
  - Alcances: El proyecto se limita al diseño, programación y ensamblaje físico del hardware (Casco). El sistema será capaz de adquirir datos del sensor IMU a través del protocolo I2C, procesar las variables de aceleración y giroscopio en el ESP32 para detectar caídas, y transmitir de forma exitosa una alerta (flag lógico) mediante la interfaz BLE a un teléfono inteligente en un radio no mayor a 10 metros. Se entregará un prototipo funcional montado en un casco de prueba.
## **Limitaciones:**
  - Dependencia del Smartphone: El prototipo *no* envía mensajes SMS por sí mismo; depende integralmente de que el teléfono inteligente del usuario esté encendido, vinculado por BLE y con cobertura de red celular.
  - Pruebas destructivas: Las pruebas de validación del algoritmo se realizarán en entornos controlados y simulados (caídas de escritorio o golpes en reposo). Por seguridad y presupuesto, no se realizarán pruebas de choque en vehículos en movimiento a altas velocidades.
  - Integridad física: En caso de un impacto catastrófico que destruya el hardware adherido al casco, el sistema podría verse imposibilitado de emitir la alerta.
## **Análisis de Riesgos y Plan de Mitigación**
En el desarrollo de sistemas embebidos orientados a la seguridad, es vital prever escenarios de falla operativa o condiciones adversas que puedan comprometer el funcionamiento del dispositivo. A continuación, se presenta una matriz de riesgos identificados durante la fase de planeación, junto con las estrategias técnicas de mitigación que se implementarán en el código y en el hardware del Sistema SIDAM para garantizar su fiabilidad:
|  |  |  |  |
| :- | :- | :- | :- |
| **Nivel de Riesgo** | **Riesgo Identificado** | **Causa Potencial** | **Estrategia de Mitigación (Software / Hardware)** |
| **Alto** | **Falsos positivos (Falsas alarmas)** | Movimientos bruscos convencionales, como manipular el casco con las manos, dejarlo caer al suelo desde una baja altura o pasar por un tope a gran velocidad. | Implementación de una lógica de "ventana de cancelación". Al detectar un posible impacto, se activará un zumbador de advertencia (programado en la Fase 3) durante una ventana pendiente de definir (el anteproyecto menciona 10 y 15 segundos), permitiendo al usuario cancelar la alerta antes de que se transmita al Smartphone. |
| **Alto** | **Pérdida del enlace inalámbrico ** | Interferencia electromagnética o alejamiento momentáneo del Smartphone fuera del rango del protocolo Bluetooth Low Energy (BLE). | Prevemos un watchdog, un mecanismo que reinicia el programa si queda bloqueado, y una rutina para recuperar la conexión Bluetooth cuando se pierda. Son medidas propuestas para fases posteriores; aún no las implementamos ni validamos. |
| **Medio** | **Daño físico a los componentes electrónicos** | Exposición a la intemperie (lluvia, polvo, humedad) o desprendimiento de los sensores (IMU) y batería debido a la vibración constante de la motocicleta. | Ensamblaje e integración del hardware dentro de una carcasa de impresión 3D resistente a impactos y sellada. Fijación rígida del módulo IMU (MPU6050) para evitar lecturas ruidosas por vibración mecánica. |
| **Medio** | **Agotamiento prematuro de la energía** | La lectura constante del sensor y el funcionamiento de la placa podrían agotar la batería de polímero de litio (LiPo) de 3.7 V. Aún no medimos autonomía; alimentamos las pruebas de fase 2 por USB. | Prevemos evaluar modos de suspensión del ESP32 (Deep Sleep y Light Sleep), que reducen su actividad y consumo. El sensor podría enviar una señal para reactivarlo. Todavía debemos definir y probar esta estrategia sin perder los movimientos que buscamos detectar. |
| **Bajo** | **Falla del Smartphone (Celular apagado o sin red)** | Limitación arquitectónica (dependencia del celular). El dispositivo celular se queda sin batería o sufre daños irreparables durante el choque. | Prevemos una alerta local de respaldo: si falla el envío al teléfono, un zumbador y luces podrían avisar a personas cercanas. Esta función es una propuesta futura; no la hemos implementado ni medido. |

## **Presupuesto Estimado:**
Se presenta el siguiente presupuesto aproximado basado en precios de menudeo actuales en plataformas como Mercado Libre México y Amazon México (incluyendo costos de envío o compras por unidad) y tiendas de electrónica físicas:
|  |  |  |
| :- | :- | :- |
| Microcontrolador ESP32 (Placa de desarrollo NodeMCU/DevKit) | $210 | \[image\] |
| Módulo IMU (MPU6050 / GY-521) | $152 | \[image\] |
| Batería LiPo (3.7v 500mAh - 1000mAh) | $229 | \[image\] |
| Módulo de carga TP4056 (Con protección USB-C) | $30 | \[image\] |

  - Kit de electrónica (Zumbador, cables Dupont, resistencias, LEDs, placa perforada): $150
  - Carcasa (impresión 3D resistente a impactos ): $150
  - Costo Total Estimado por Prototipo: $921
## **Fase 2: Interfaz I2C y adquisición de datos inerciales**
### **2.1. Planteamiento de la solución y montaje experimental**
En esta fase implementamos la comunicación entre la ESP32-C3 y la IMU, la adquisición de aceleración y velocidad angular en tres ejes, el filtrado y la visualización serial. Realizamos las pruebas el 15 de octubre de 2026. Aunque el cronograma ubicaba la fase del 14 de septiembre al 9 de octubre, aquí registramos nuestra fecha real de ejecución.
Utilizamos una ESP32-C3 SuperMini, un módulo rotulado MPU6050, protoboard, cables y alimentación USB. Obtuvimos WHO\_AM\_I=0x70, identidad documentada del MPU6500, y dirección I2C=0x68 con AD0 a tierra (TDK InvenSense, s.f.). Adaptamos el firmware, que inicialmente solo admitía MPU6050, para reconocer ambos modelos. Esta lectura no nos permite certificar la autenticidad del componente.
### **Conexiones utilizadas**
Conectamos 3V3 de la ESP32-C3 a VCC del módulo; GND a GND; GPIO4 a SDA; GPIO5 a SCL; y GND a AD0. Dejamos INT, XDA y XCL sin conectar. Usamos niveles lógicos de 3.3 V y tierra común. Asignamos SDA/SCL explícitamente en el código, sin usar los valores 8/9 de algunos diagramas de SuperMini.
\[image\]
### **Entorno y procedimiento**
Desarrollamos en C el firmware, es decir, el programa que ejecuta la ESP32-C3, con ESP-IDF v6.1-beta1, el entorno de desarrollo de Espressif. Usamos el USB de la placa para enviar datos a la computadora. Capturamos con Python: pyserial recibe los datos y matplotlib dibuja las gráficas. Comprobamos el arranque y medimos reposo, filtrado, movimiento y seis orientaciones.
### **2.1.1. Método de desarrollo y requisitos de fase 2**
Seguimos prototipado iterativo de sistemas embebidos: definimos el alcance, montamos el hardware, implementamos una función, la probamos y corregimos las anomalías antes de ampliar el prototipo. Primero verificamos la identidad I2C; después incorporamos lectura, EMA, captura serial y orientación. Así describimos nuestro proceso real, sin atribuirle una certificación industrial.
En la siguiente matriz definimos cuatro requisitos, identificados con R y un número. Los verificamos mediante pruebas descritas en 2.6. Los umbrales de reposo son criterios internos del banco de pruebas; no son tolerancias garantizadas por el fabricante ni criterios para detectar accidentes.
|  |  |  |
| :- | :- | :- |
| Requisito | Criterio interno de aceptación | Verificación |
| R1. Interfaz I2C | Sensor responde; identidad admitida y registros leídos coinciden con la configuración escrita. | Arranque y registro de consola. |
| R2. Adquisición | Seis ejes y timestamps; intervalo mediano cercano a 20 ms (guía: 15–25 ms). En reposo, magnitud mediana entre 0.85 y 1.15 g. | Reposo y seis orientaciones; estabilidad prolongada pendiente. |
| R3. Filtrado | Desviación estándar EMA menor que la entrada por eje en el mismo tramo inmóvil, descartando el primer segundo. | Comparación del filtro; reposo\_02.csv. |
| R4. Visualización | CSV de 19 campos y gráficas con unidades; mostrar reposo y movimiento, conservando datos originales. | CSV y figuras F2-3 a F2-6. |

### **Secuencia aplicada**
1\. Definimos seis ejes, filtrado y visualización como alcance. 2. Conectamos SDA=4, SCL=5 y AD0 a tierra. 3. Implementamos inicialización, lectura y conversión de unidades. 4. Configuramos DLPF y comparamos EMA con su entrada. 5. Probamos reposo, movimiento y posiciones ±X/±Y/±Z. 6. Corregimos la identificación del sensor, mejoramos el diagnóstico y añadimos captura continua. Dejamos BLE y detección para las fases posteriores.
### **Criterio para interpretar el avance**
Consideramos demostrado un requisito solo cuando contamos con código ejecutado y evidencia identificable. Distinguimos las mejoras propuestas de las implementadas y las pruebas previstas de las comprobadas. Vinculamos los resultados con CSV y figuras, y mantenemos pendientes los casos aún no ejecutados.
### **Evidencia fotográfica del montaje**
Mostramos nuestro montaje de adquisición en protoboard: ESP32-C3 SuperMini, módulo inercial y cableado. Incluimos dos vistas complementarias para documentar las conexiones físicas que utilizamos.
\[image\] \[image\]
*Figura F2-1. Nuestro montaje: izquierda, ESP32-C3 SuperMini y conexiones; derecha, módulo inercial y cableado. Fuente: fotografías propias (Equipo SIDAM, 2026).*
Aunque el módulo está rotulado MPU6050, documentamos su identificación electrónica como MPU6500 en el apartado 2.1. Usamos las fotografías para complementar el registro de conexiones y las pruebas funcionales; no las tomamos como sustituto de una comprobación eléctrica de continuidad.
### **2.2. Elaboración: adquisición y acondicionamiento**
Configuramos la ESP32-C3 para iniciar la comunicación I2C a 100 kHz. Buscamos el sensor en las direcciones 0x68 y 0x69 y consultamos WHO\_AM\_I, su registro de identificación. La notación 0x expresa números hexadecimales usados para direcciones y registros. Reiniciamos el sensor y comprobamos sus ajustes leyendo lo escrito; informamos los fallos y omitimos las lecturas fallidas (Espressif Systems, s.f.-b).
Elegimos rangos de ±2 g para aceleración y ±250 grados/s para giro; g representa la aceleración de la gravedad. Ajustamos ACCEL\_CONFIG y GYRO\_CONFIG, los registros que controlan esos rangos. Configuramos el filtro digital interno DLPF en nivel 3 y el divisor SMPLRT\_DIV en 19: obtenemos 50 lecturas por segundo (50 Hz) nominales (TDK InvenSense, s.f.).
Cada 20 ms comprobamos DATA\_RDY, la señal que indica una lectura nueva, en el registro INT\_STATUS. Recibimos 14 bytes, unidades de información digital, desde ACCEL\_XOUT\_H. Combinamos pares de bytes en números de 16 bits con signo; big-endian significa que recibimos primero el byte de mayor peso. Extraemos las seis medidas y omitimos la temperatura. Convertimos a unidades físicas así:
a \[g\] = lectura\_acelerómetro / 16384
ω \[grados/s\] = lectura\_giroscopio / 131
### **Filtro de media móvil exponencial (EMA)**
y\[n\] = 0.2 x\[n\] + 0.8 y\[n−1\];   y\[0\] = x\[0\]
En la fórmula, x\[n\] es la lectura actual, y\[n\] el resultado suavizado y y\[n−1\] el resultado anterior: damos 20% de peso a la lectura nueva y 80% al historial. Aplicamos EMA a cada eje. Suaviza fluctuaciones, pero retrasa los cambios; las lecturas «sin EMA» ya pasan por el filtro interno del sensor. Conservamos la gravedad en la aceleración y medimos velocidad de giro, no ángulos. Aún no corregimos el sesgo, un desplazamiento sistemático de la lectura.
### **Interfaz serial y visualización**
Guardamos las lecturas en un CSV, un archivo de tabla con valores separados por comas. Cada fila contiene tiempo, seis números originales del sensor, seis valores en unidades físicas y seis valores suavizados. Con --continuo adquirimos hasta cerrar la ventana o pulsar Ctrl+C. Conservamos todas las muestras válidas; solo la gráfica en vivo muestra las últimas 500. El historial completo queda en el archivo.
### **2.2.1. Flujo de ejecución y código empleado**
\[image\]
*Figura F2-2. Flujo funcional de la adquisición implementada. El retorno tras cada ciclo vuelve a consultar DATA\_RDY. Fuente: firmware/main/sidam.c (Equipo SIDAM, 2026).*
A continuación mostramos fragmentos de nuestro firmware. En la función de lectura escribimos la dirección del registro y recibimos los bytes en una transacción; después interpretamos el signo y aplicamos la escala correspondiente.
return i2c\_master\_transmit\_receive(imu, \&reg, 1,
                                  out, len, 100);
uint16\_t u = ((uint16\_t)p\[0\] \<\< 8) | p\[1\];
return (int16\_t)((u & 0x8000) ? (int32\_t)u - 65536 : u);
scaled\[i\] = raw\[i\] / (i \< 3 ? 16384.0f : 131.0f);
filtered\[i\] = first ? scaled\[i\] :
    ALPHA \* scaled\[i\] + (1 - ALPHA) \* filtered\[i\];
Elegimos ALPHA=0.2 y PERIOD\_MS=20. Inicializamos EMA con el primer valor, conservamos seis enteros y publicamos las series físicas con y sin EMA. Cuando ocurre un error I2C reiniciamos el estado del filtro para no prolongar una señal obsoleta.
En visualizar.py comprobamos que cada fila tenga 19 números finitos, guardamos el archivo y mostramos las curvas; --continuo permite cerrar manualmente. En analizar.py verificamos que las marcas de tiempo aumenten, descartamos el primer segundo de reposo y calculamos magnitud, medias y desviaciones estándar. Entregamos ambos programas completos junto con estos extractos.
### **2.3. Resultados: reposo y efecto del filtro**
Analizamos reposo\_02.csv, que capturamos con el módulo inmóvil: 1497 muestras en 29.920 s entre la primera y la última. Obtuvimos intervalos mediano y máximo de 20 ms, sin huecos mayores de 40 ms. Calculamos una magnitud mediana de 1.02534 g, aproximadamente 2.53% por encima de 1 g.
Descartamos el primer segundo y calculamos la desviación estándar (σ), que mide cuánto fluctúan las lecturas alrededor de su promedio. Un valor menor indica menos variación. Calculamos su reducción con 100 × (1 − σEMA/σsin\_EMA), comparando con y sin el filtro EMA. Este porcentaje mide suavizado; no es precisión absoluta ni tasa de detección de accidentes.
|  |  |  |  |  |
| :- | :- | :- | :- | :- |
| **Eje / unidad** | **Media** | **σ sin EMA** | **σ EMA** | **Reducción** |
| ax (g) | 1.02433 | 0.00341 | 0.00088 | 74.186% |
| ay (g) | −0.03710 | 0.00317 | 0.00144 | 54.783% |
| az (g) | 0.02577 | 0.00676 | 0.00549 | 18.710% |
| gx (°/s) | 0.11166 | 0.45576 | 0.22213 | 51.262% |
| gy (°/s) | 1.93385 | 0.32576 | 0.21477 | 34.073% |
| gz (°/s) | 0.31481 | 0.19026 | 0.12011 | 36.871% |

Obtuvimos medias de giro de X=0.11166, Y=1.93385 y Z=0.31481 grados/s. Las interpretamos como estimaciones del sesgo en esta sesión de reposo: observamos que EMA suaviza las fluctuaciones, pero no elimina ese desplazamiento.
\[image\]
*Figura F2-3. Reposo: aceleración X y giro Y con y sin EMA. Fuente: reposo\_02.csv (Equipo SIDAM, 2026).*
### **2.4. Experimentación: verificación de ejes y signos**
Reorientamos manualmente el módulo y sostuvimos posiciones donde cada componente de aceleración era dominante, positiva o negativa. En la tabla resumimos las seis posiciones con tiempos relativos al inicio de cada captura. Presentamos valores aproximados, salvo las medianas indicadas para −X.
|  |  |  |  |
| :- | :- | :- | :- |
| **Posición** | **Componente (g)** | **Intervalo (s)** | **Captura CSV** |
| \+X | \+1.02 | 4–8 | orientaciones\_01 |
| −X | −0.97321 | 167.36–183.94 | orientacion\_continua\_01 |
| \+Y | \+0.984 | 6–14 | orientaciones\_02 |
| −Y | −1.01 | 24–30 | orientaciones\_01 |
| \+Z | \+1.04 a +1.05 | 18–24 | orientaciones\_02 |
| −Z | −0.96 | 14–18 | orientaciones\_01 |

Localizamos −X en nuestra captura continua de 12797 muestras y 256.200 s. Seleccionamos 16.580 s continuos con X entre −1.15 y −0.85 g y valores absolutos de Y/Z menores de 0.25 g. Calculamos medianas de X=−0.97321 g, Y=+0.01459 g y Z=+0.14117 g. Observamos cierta inclinación por la componente Z residual.
\[image\]
*Figura F2-4. Intervalo −X confirmado. Fuente: menos\_x\_confirmado.csv; tiempo reiniciado a cero solo en la gráfica (Equipo SIDAM, 2026).*
Con las seis posiciones verificamos la respuesta por eje y signo. No las presentamos como una calibración completa de seis caras, pues todavía no ajustamos ganancias ni offsets a partir de estas mediciones.
### **2.4.1. Evidencia conjunta y registro de arranque**
Reunimos en la figura tramos de las tres capturas de orientación. Mantuvimos la escala de ±1.25 g para comparar signos y reiniciamos el tiempo de cada panel a cero solo para presentación. Mostramos lecturas sin EMA, ya acondicionadas por el DLPF interno.
\[image\]
*Figura F2-5. Seis orientaciones: +X/−Y/−Z de orientaciones\_01.csv, +Y/+Z de orientaciones\_02.csv y −X de orientacion\_continua\_01.csv. Fuente: Equipo SIDAM (2026).*
### **Transcripción de nuestro registro de arranque**
I (74) SIDAM: Pines configurados: SDA=GPIO4 SCL=GPIO5
I (226) SIDAM: I2C=0x68 WHO\_AM\_I=0x70
I (226) SIDAM: Modelo identificado por WHO\_AM\_I: MPU6500
Transcribimos el registro tal como apareció en la consola, sin reconstruir una captura de pantalla. Con la cabecera CSV y las filas de 362, 382, 402, 422, 442 y 462 ms comprobamos el inicio de adquisición. En las figuras F2-3 a F2-6 presentamos nuestras pruebas de reposo, orientación y movimiento.
### **2.5. Experimentación: movimiento y entregables**
Conservamos nuestra primera captura como reposo\_01.csv, aunque contiene movimientos y cambios de orientación. La utilizamos como evidencia exploratoria de movimiento: registramos 1487 muestras en 29.800 s, con intervalo mediano de 20 ms y máximo de 40 ms.
\[image\]
*Figura F2-6. Movimiento manual: seis canales con y sin EMA. Fuente: reposo\_01.csv completo (Equipo SIDAM, 2026).*
Publicamos el firmware, las herramientas, los CSV, las gráficas, las fotografías y la bitácora en el [repositorio público SIDAM](https://github.com/Julian-Darkstar/sidam/tree/fase-2). La versión fase-2 identifica nuestra entrega; docs/04\_indice\_evidencias.md relaciona los archivos con las secciones de este informe.
### **Balance de la fase y pruebas complementarias**
Comprobamos la cadena sensor → I2C → ESP32-C3 → CSV → gráfica: seis ejes, ritmo nominal de 50 Hz, suavizado cuantificado y respuesta en seis orientaciones. Nos quedan pendientes giros controlados por eje, 60 s de reposo con revisión de errores y arranque sin sensor. Aún no evaluamos temperatura, compensamos sesgos ni validamos impactos. Abordaremos detección, BLE y montaje definitivo en las fases posteriores.
### **2.6. Revisión: plan de pruebas y estados**
Identificamos cada prueba con P y un número: P01 a P07. La tabla explica qué hacemos, qué esperamos, qué observamos y su estado. «Comprobada» indica que contamos con evidencia; «Pendiente» indica que aún falta ejecutarla. Aplicamos estos criterios al software y al sensor de fase 2, sin acreditar detección de accidentes.
|  |  |  |  |
| :- | :- | :- | :- |
| ID | Procedimiento y resultado esperado | Resultado observado / evidencia | Estado |
| P01 | Arrancar conectado: respuesta I2C, identidad válida y configuración verificada. | 0x68; WHO\_AM\_I=0x70; el firmware continúa y emite datos. Log transcrito en 2.4.1. | Comprobada |
| P02 | Reposo \~30 s: magnitud 0.85–1.15 g; medias de giro \|ω\|\<10 °/s (criterio inicial). | 1497 muestras; magnitud 1.02534 g; medias 0.11166, 1.93385 y 0.31481 °/s. reposo\_02.csv. | Comprobada |
| P03 | Sostener ±X/±Y/±Z: componente dominante y signo compatibles con gravedad. | Seis posiciones en tres capturas; tabla de 2.4 y figura F2-5. No es calibración completa. | Comprobada |
| P04 | Girar cada eje en ambos sentidos: el canal correspondiente cambia de signo. | Hay movimiento exploratorio; faltan tres ensayos controlados por eje y evidencia asociada. | Pendiente |
| P05 | Comparar desviación antes/después de EMA en reposo; esperar disminución. | Menor desviación en seis canales; reducción 18.710%–74.186%. Tabla de 2.3. | Comprobada |
| P06 | Reposo 60 s: medir intervalos, huecos \>40 ms y revisar consola; objetivo cero errores. | 30 s con intervalos de 20 ms; 256 s con movimiento. Falta ensayo específico y log simultáneo. | Pendiente |
| P07 | Arrancar sin sensor: diagnóstico de fallo y ausencia de muestras. Reconectar y reiniciar. | Comportamiento previsto en código; no se documentó una ejecución física de este caso. | Pendiente |

En las pruebas pendientes registraremos fecha y versión, conservaremos datos y consola y compararemos con el resultado esperado; corregiremos y repetiremos si falla. Para probar el arranque sin sensor cortaremos USB antes de retirarlo y lo reconectaremos antes de reiniciar. No necesitamos golpes ni caídas.
No interpretamos un CSV sin huecos como prueba de ausencia absoluta de errores I2C, porque solo guarda muestras válidas. Distinguimos la observación del monitor y los contadores de fallos como evidencias complementarias.
### **2.7. Correcciones realizadas y trazabilidad**
|  |  |  |
| :- | :- | :- |
| Anomalía observada | Corrección aplicada | Verificación existente |
| Inicialización rechaza WHO\_AM\_I=0x70. | Reconocer MPU6500 y configurar ACCEL\_CONFIG2; conservar rechazo de identidades desconocidas. | Arranque correcto y CSV real. |
| Tiempo de captura insuficiente para ajustar postura. | Añadir --continuo y cierre manual; mostrar valores EMA y eje dominante. | Captura continua y tramo −X de 16.580 s. |
| FileExistsError al reutilizar nombre de CSV. | Conservar apertura exclusiva y usar nombres nuevos; no sobrescribir evidencia. | Capturas \_02, \_03 y \_04 guardadas. |
| Archivo llamado −X corresponde a otra postura. | Validar signo con datos y no con el nombre; repetir hasta identificar −X. | Mediana X=−0.97321 g en tramo confirmado. |

### **Cumplimiento de los objetivos de esta entrega**
|  |  |  |
| :- | :- | :- |
| Objetivo | Evidencia y resultado | Interpretación |
| R1. Comunicar IMU y ESP32-C3. | Log de inicio; respuesta en 0x68 e identidad 0x70; verificación de registros. | Demostrado en el montaje. |
| R2. Adquirir seis ejes. | CSV crudo y físico; 50 Hz observados en reposo; seis orientaciones. | Demostrado; no valida impactos. |
| R3. Estabilizar señales. | EMA con menor desviación estándar en los seis canales. | Demostrado en reposo; conserva sesgo. |
| R4. Visualizar y conservar datos. | Gráficas de reposo, orientación y movimiento; CSV y bitácora. | Demostrado; CSV completo y gráfica móvil. |

Durante nuestra captura continua de 256.200 s mantuvimos la adquisición con movimientos. No la usamos como sustituto de los 60 s de reposo con revisión simultánea de errores que aún debemos probar. Con las seis posiciones comprobamos eje y signo, sin afirmar una calibración completa.
### **2.8. Conclusiones y comparación con otras implementaciones**
En fase 2 obtuvimos un banco funcional de adquisición inercial: I2C, seis ejes, conversión, EMA, CSV y visualización. En reposo registramos 1497 muestras, intervalos de 20 ms y magnitud mediana de 1.02534 g. Redujimos la desviación estándar entre 18.710% y 74.186%; todavía no medimos sensibilidad ni especificidad para detectar accidentes.
|  |  |  |
| :- | :- | :- |
| Implementación | Alcance documentado | Relación con SIDAM |
| SIDAM, fase 2 (Equipo SIDAM, 2026). | ESP32-C3 + IMU identificada MPU6500; sondeo de registros, 50 Hz nominales, EMA y CSV. | Banco educativo probado en reposo y movimientos; sin clasificador validado. |
| MPU6050 driver, Espressif (s.f.-c). | Controlador C por I2C; lectura cruda/física, ajuste de sensibilidad y soporte de dato listo. | Compartimos la lectura de seis ejes y las escalas; implementamos nuestro propio controlador y adaptamos MPU6500. |
| SisFall (Sucerquia et al., 2017). | Dispositivo con dos acelerómetros y un giroscopio; conjunto de actividades y caídas publicado a 200 Hz. | Lo tomamos como referencia de protocolo y datos etiquetados; no reproducimos ese dispositivo ni probamos detección. |

Comparamos el alcance documentado con SisFall y el controlador de Espressif. No ejecutamos clasificadores de SisFall ni comparamos exactitud entre experimentos distintos.
### **Limitaciones encontradas**
Reconocemos que el rango ±2 g puede saturarse durante impactos; solo ensayamos movimientos manuales. Observamos suavizado y retardo con EMA, pero conservamos el sesgo de giro Y de 1.93385 grados/s. No medimos el retardo extremo a extremo ni estabilidad térmica. Trabajamos en protoboard con USB; aún no validamos autonomía, BLE, casco ni accidentes.
### **Mejoras y adaptaciones futuras**
Completaremos las pruebas de giros controlados, reposo durante 60 s con revisión de errores y arranque sin sensor. Después corregiremos sesgos y repetiremos las mediciones. Evaluaremos otros filtros, rangos y frecuencias. Consideraremos una cola de lecturas (FIFO), avisos automáticos de dato nuevo y conteo de pérdidas. Antes de integrar detección y BLE al casco, definiremos y ejecutaremos sus pruebas.
### **Decisiones de requisitos todavía pendientes**
Planteamos ventanas de cancelación de 10 y 15 s y una alerta menor de 3 s. Antes de fase 3 acordaremos la ventana y si la meta corresponde a detección, prealerta o alerta definitiva. Ambas decisiones siguen pendientes; no declaramos cumplidas esas metas.
## **Fase 3 Algoritmo de detección e interfaz BLE**
### **Avance experimental al 19 de noviembre de 2026**
Integramos la adquisición inercial de la fase 2 con un detector de secuencias, una prealerta cancelable y comunicación Bluetooth con el teléfono. Comprobamos el intercambio con nRF Connect y desarrollamos una app Android que muestra el estado y reproduce el aviso. El ensayo con el sensor real activó la prealerta con parámetros reducidos y permitió cancelarla. Este resultado comprueba la integración de laboratorio; no acredita detección de accidentes reales.
### **3.1 Planteamiento de la solución**
Buscamos convertir las lecturas del sensor en un aviso que podamos revisar y cancelar antes de confirmar la alerta. Una aceleración alta aislada no basta para tomar esa decisión: combinamos aceleración, giro y reposo posterior. La placa decide el estado y conserva el reloj; el teléfono presenta el aviso y solicita la cancelación.
Seguimos un desarrollo incremental. Primero probamos lectura y escritura BLE; después añadimos notificaciones, audio, ventana de cancelación y detector. Verificamos la lógica con datos controlados antes de pasar al sensor real. En cada incremento conservamos código, registros y evidencia de la prueba para identificar qué versión produjo cada resultado.
El anteproyecto ubicaba esta fase del 12 de octubre al 6 de noviembre. Ejecutamos los incrementos aquí documentados el 16 y el 19 de noviembre de 2026. Conservamos el cronograma original y registramos las fechas reales, sin presentar una ejecución posterior como si se hubiera realizado dentro del plazo previsto.
#### **Adaptaciones respecto al anteproyecto**
Sustituimos el zumbador por audio generado en Android y usamos cancelación en pantalla. No conectamos pulsador ni zumbador. Además del escáner BLE genérico previsto, elaboramos una app propia de pruebas. La ventana elegida es de 15 s. Separamos ese plazo de la duración del reconocimiento y del envío inalámbrico: esperar la cancelación impide interpretar la alerta definitiva como un envío anterior al vencimiento.
En esta entrega trabajamos con alimentación USB y uso de la app en primer plano. Las llamadas al contacto de emergencia, el funcionamiento autónomo con batería y el montaje definitivo en casco quedan fuera de la demostración presentada.
### **3.2 Elaboración del sistema**
#### **Montaje y adquisición**
Reutilizamos la ESP32-C3 SuperMini y el módulo vendido como MPU6050. La lectura WHO\_AM\_I del registro 0x75 devuelve 0x70, correspondiente a MPU6500; por eso identificamos el sensor por su respuesta electrónica y no solamente por la etiqueta comercial. Utilizamos ESP-IDF v6.1-beta1 y firmware en C; las propiedades del sensor y el enlace BLE se apoyan en TDK InvenSense y Espressif Systems, citados al final.
Conectamos 3V3 a VCC, GND a GND, GPIO4 a SDA, GPIO5 a SCL y AD0 a tierra. SDA lleva los datos y SCL el reloj de I2C, configurado a 100 kHz. La dirección observada es 0x68. Estos números de GPIO corresponden a la configuración del firmware y no a los nombres I2C predeterminados de todos los diagramas de la placa.
Ampliamos los rangos a ±8 g y ±1000 grados/s. Convertimos aceleración dividiendo el valor crudo entre 4096 y giro entre 32.8, según las escalas del MPU6500. g expresa aceleración respecto a la gravedad y grados/s expresa velocidad angular. Configuramos un periodo nominal de 10 ms, equivalente a 100 muestras por segundo. La ejecución de tareas y la salida serial pueden alterar el intervalo real, por lo que lo revisamos en las capturas.
El detector recibe unidades físicas antes del filtro EMA de visualización. EMA, media móvil exponencial, conserva alfa 0.2 para suavizar las gráficas; no usamos su salida para decidir el pico. El sensor mantiene su filtrado interno, por lo que la señal recibida tampoco es una medida ideal sin acondicionamiento. El flujo CSV conserva 19 campos y solo contiene lecturas físicas válidas.
ax\_g = ax\_raw / 4096.0f;
gx\_dps = gx\_raw / 32.8f;
filtrado = 0.2f \* actual + 0.8f \* anterior;
*Expresiones equivalentes a la conversión y al EMA de firmware/main/sidam.c. Los valores crudos de esta fase deben interpretarse con estas escalas, no con las escalas de ±2 g y ±250 grados/s usadas en fase 2.*
Conservamos la captura continua en la computadora: limitar la ventana visible no termina el muestreo ni recorta el CSV. El usuario detiene la captura cuando necesita concluirla.
### **3.2.1 Algoritmo de aceleración giro y reposo**
Implementamos el detector en sidam\_detector.c, separado de Bluetooth y de la pantalla. Así podemos probar la decisión con señales conocidas y volver a usar el mismo código al adquirir datos reales. Trabajamos con la magnitud del vector de aceleración y la del giro corregido. La magnitud de aceleración incluye la gravedad: en reposo esperamos cerca de 1 g, cualquiera que sea la orientación de la placa.
#### **Estimación de sesgo y validación de datos**
Al activar, exigimos al menos 200 muestras y 1.9 s de reposo. La aceleración debe quedar entre 0.85 y 1.15 g y el giro sin corregir por debajo de 10 grados/s. También limitamos su dispersión: desviación estándar de cada eje de giro hasta 1.5 grados/s y de la magnitud de aceleración hasta 0.03 g. Si el montaje se mueve, reiniciamos la estimación. El promedio de giro en reposo se resta después a cada eje como sesgo; no calibramos con ello la aceleración.
Rechazamos datos no finitos y tiempos no crecientes. Una separación mayor de 50 ms entre muestras obliga a recalibrar; la ausencia de lectura válida durante más de 100 ms informa falta de datos. También descartamos valores próximos al límite de rango: 7.9 g o 990 grados/s en cualquier componente. Estas condiciones evitan tratar una lectura incompleta o saturada como un pico medido correctamente.
#### **Secuencia para iniciar la prealerta**
Abrimos un candidato al alcanzar el umbral de aceleración. Exigimos giro suficiente dentro de los primeros 1.5 s y luego 1.5 s continuos de reposo. Para el reposo final pedimos magnitud de 0.85 a 1.15 g, giro corregido menor de 8 grados/s y cambio entre vectores consecutivos de aceleración menor de 0.06 g. El candidato caduca a los 5 s. Al reconocerlo imponemos una pausa de 10 s antes de otra secuencia.
if (d-\>stage == DET\_READY) {
 if (a \>= (d-\>soft\_profile ? SIDAM\_SOFT\_IMPACT\_G
                         : SIDAM\_IMPACT\_G)) {
  d-\>stage = DET\_IMPACT;
  d-\>impact\_ms = ms;
  d-\>rotated = w \>= (d-\>soft\_profile
    ? SIDAM\_SOFT\_ROTATION\_DPS : SIDAM\_ROTATION\_DPS);
  d-\>quiet\_active = false;
 }
 return false;
}
*Fragmento de sidam\_detector\_feed, reformateado para lectura. a es magnitud de aceleración, w magnitud del giro corregido y ms el tiempo de la muestra. Abrir candidato devuelve falso: aún no se ha completado el patrón.*
### **3.2.2 Perfiles y procedencia de cada evento**
Conservamos dos perfiles de movimiento. El original exige aceleración de al menos 3.0 g y giro de al menos 120 grados/s. Para comprobar el montaje sin golpes ni caídas añadimos un ensayo físico suave de 1.20 g y 30 grados/s. Ambos conservan los mismos tiempos y criterios de reposo. Los parámetros son decisiones experimentales de ingeniería; no son umbrales médicos ni valores validados para accidentes.
Al arrancar dejamos el detector desactivado. ARM\_SOFT activa el ensayo suave; ARM conserva el perfil original para uso técnico. DISARM desactiva el detector y no cancela una prealerta ya iniciada. Cambiar perfil reinicia la estimación de sesgo. Las recuperaciones por datos faltantes, ruido o saturación conservan el perfil elegido.
#### **Cómo distinguimos las pruebas**
S identifica una prealerta iniciada directamente con SIM; sirve para probar temporización y comunicación sin sensor. T identifica la secuencia sintética procesada por una instancia del mismo detector en la placa. E identifica lecturas del sensor real con los umbrales reducidos. D queda reservado al sensor real con el perfil original. Conservamos el origen al cancelar, vencer y consultar el estado después de reconectar.
La prueba REPLAY utiliza datos ficticios de reposo, aceleración de 3.5 g y giro de 150 grados/s, seguidos de reposo. El reconocimiento ocurre al procesar la muestra 353, a 3520 ms virtuales. Esos tiempos pertenecen a la secuencia de prueba; no miden latencia Bluetooth. Las muestras artificiales no se insertan en el CSV del sensor ni se usan para corregir su sesgo.
#### **Concurrencia y errores**
La tarea de adquisición entrega cambios de estado y eventos a una cola de FreeRTOS. El proceso BLE los publica sin ejecutar toda la adquisición dentro de una llamada de radio. Una generación de configuración permite ignorar mensajes pendientes de una activación anterior. Esto evita atribuir a un perfil nuevo un resultado calculado antes del cambio.
REPLAY requiere vigilancia, detector físico desactivado y suscripción de estado. Se detiene si desconectamos o deshabilitamos los avisos antes del reconocimiento. Si excede diez segundos reales o termina sin patrón, informa fallo y no fuerza la prealerta. Una vez iniciada la prealerta, perder conexión no cancela su reloj.
Estos incrementos están implementados en C y Java. No incorporamos una rutina escrita por nosotros en ensamblador ni la presentamos como parte del código desarrollado. La separación en módulos facilita revisar y probar la lógica independientemente del hardware.
### **3.2.3 Estados de prealerta y comunicación Bluetooth**
La ESP32 controla vigilancia, prealerta, cancelación y alerta. Tras un reconocimiento inicia una ventana real de 15 s. Si acepta CANCEL con el identificador vigente antes del vencimiento, publica cancelación y, después de 2 s, vuelve a vigilancia. Una cancelación tardía no revierte una alerta. Al vencer, conserva alerta hasta aceptar RESET con el mismo identificador; así la pantalla puede recuperar el resultado después de una desconexión.
sidam\_prealert\_update(s, now);
if (s-\>phase \!= SIDAM\_PRE) return false;
s-\>phase = SIDAM\_CANCELLED;
s-\>deadline\_ms = now + 2000;
*Extracto de la rama de cancelación de sidam\_prealert\_command. Antes de estas líneas validamos el comando y su identificador. Evaluar primero el reloj evita aceptar una cancelación que llegó después del plazo.*
Usamos BLE, Bluetooth de bajo consumo, para transmitir mensajes pequeños; el audio no viaja desde la ESP32. Mediante GATT organizamos un servicio con características, que son datos con operaciones de lectura, escritura o notificación. Una notificación actualiza el teléfono después de suscribirse; una lectura consulta el valor cuando el cliente lo solicita (Espressif Systems, s. f.-d; Android Developers, s. f.-a).
Servicio propio: 7a1d0001-8e10-4b7c-a321-19d8c0f2b601. Estado de prealerta: 7a1d0002-8e10-4b7c-a321-19d8c0f2b601, con lectura y notificación. Comandos: 7a1d0003-8e10-4b7c-a321-19d8c0f2b601, con escritura. Estado del detector: 7a1d0004-8e10-4b7c-a321-19d8c0f2b601, con lectura y notificación. Los números 0002, 0003 y 0004 forman parte del inicio de cada UUID, identificador único de la característica.
Un mensaje S:4:PRE:15 significa origen SIM, evento número 4, prealerta y 15 segundos restantes. S:4:ALERT:0 conserva el evento y señala plazo agotado. En un ensayo físico suave el primer campo es E. Los estados del detector usan R:, por ejemplo R:OFF para desactivado y R:E\_READY para ensayo suave preparado. El descriptor 0x2902 habilita avisos en la conexión actual.
Solicitar TEST genera un aviso de diagnóstico TEST\_EVENT:n; no equivale a un evento del sensor. Leer, aceptar una escritura y recibir un aviso son comprobaciones distintas. La conexión de laboratorio no utiliza vinculación autenticada y no transporta órdenes de llamada ni datos de contacto.
### **3.2.4 Aplicación Android y aviso sonoro**
Desarrollamos una pantalla de pruebas en español con Java y Android Views. La versión actual es 0.5 ensayo físico, para el Xiaomi 12 Lite con Android 14 y firmware fase-3-ensayo-06. Conservamos los instaladores anteriores para identificar las versiones de las capturas. El logo aprobado aparece en la app; la práctica independiente de Bluetooth documenta el incremento anterior y se conserva por separado.
Primero solicitamos los permisos Bluetooth de Android, buscamos SIDAM-F3 y conectamos. Después habilitamos los avisos de las dos características y leemos sus estados en orden. No activamos el detector automáticamente al abrir la pantalla. El usuario elige el ensayo; durante una operación pendiente bloqueamos comandos incompatibles y manejamos el tiempo de espera.
case "PRE":
 stateText.setText("Prealerta de ensayo físico suave");
 break;
// Al pulsar Estoy bien, enviamos el evento vigente:
writeStateCommand("CANCEL:" + currentState.id);
*Extracto ilustrativo del manejo de pantalla y de la acción de cancelación en MainActivity.java. El código completo selecciona la etiqueta según el origen E, D, T o S y muestra los segundos enviados por la placa. Pulsar el botón no declara éxito: esperamos el estado CANCEL devuelto por la ESP32.*
Reproducimos el sonido localmente con MediaPlayer y atributos de uso multimedia. Android elige la salida según la ruta de audio activa del teléfono; no establecemos conexión de audio entre ESP32 e intercomunicador. Durante la prealerta repetimos el aviso. Al vencer reproducimos un aviso de 4 s; la alerta visual permanece hasta finalizar el ensayo. Detener sonido solo silencia la app y no cancela la prealerta.
Al abandonar la pantalla detenemos sonido y conexión. La placa puede continuar su cuenta. La reconexión manual lee el estado conservado; no representa servicio en segundo plano ni recuperación automática. También detenemos audio y solicitamos estado si dejan de llegar actualizaciones durante la prealerta. Los mensajes inválidos y los eventos de diagnóstico repetidos no abren una alerta nueva.
La app no realiza llamadas. No validamos ejecución con pantalla bloqueada ni salida por intercomunicador. El funcionamiento del sonido fue confirmado durante los ensayos previos; los fotogramas del ensayo físico documentan los estados visuales y no constituyen una medición de audio.
### **3.3 Revisión y plan de pruebas**
Revisamos por separado la decisión del detector, el temporizador, el protocolo y el comportamiento en hardware. Conservamos pruebas automatizadas repetibles y ensayos en teléfono. Una compilación correcta verifica construcción del programa; no demuestra por sí sola recepción Bluetooth ni respuesta física al movimiento.
#### **Pruebas repetibles ejecutadas**
Detector: verificamos sesgo, reposo, secuencia positiva sintética, giro aislado, aceleración sin giro, falta de reposo final, pausa entre eventos, huecos de lectura, saturación, datos no finitos y tiempos repetidos. Para el perfil suave, una señal ficticia de 1.25 g y giro corregido de 40 grados/s activa únicamente ese perfil. Comprobamos que la recuperación conserva la selección de perfil.
Temporizador: revisamos inicio, vencimiento, cancelación, reintentos, identificadores antiguos y reinicio. Verificamos que los orígenes S, D, T y E permanezcan separados. Los casos Java revisan mensajes válidos e inválidos, rangos de segundos e identificadores y reconocimiento de eventos. Los registros se conservan en las carpetas de evidencia de cada incremento.
#### **Pruebas físicas y criterio de aceptación**
Enlace BLE: aceptamos lectura y respuesta en nRF Connect, escritura de un comando y recepción de avisos distintos. Prealerta: aceptamos actualización visible de cuenta y cancelación confirmada por la placa. Vencimiento: esperamos ALERT sin generar una llamada. Reconexión: verificamos que una lectura manual recupere el resultado conservado. Detector físico suave: esperamos origen E después de movimiento manual y cancelación confirmada, sin impactos al montaje.
Registramos reposo y movimientos suaves sin alerta como observación comunicada durante la versión 0.3, sin cronometraje ni registro serial sincronizado. Los videos posteriores complementan esa observación con la activación del perfil reducido. Ninguno de esos ensayos permite estimar una tasa de falsos positivos o sensibilidad general.
#### **Correcciones y verificación pendiente**
Corregimos el rechazo inicial de identidad al reconocer el MPU6500; separamos la señal del detector de EMA; distinguimos origen del evento; condicionamos la confirmación de cancelación a la respuesta de la placa y mantuvimos el estado al reconectar. Ajustamos el ensayo físico por separado para evitar intentar alcanzar los umbrales originales con el montaje en protoboard.
Queda por medir latencia con registros sincronizados, caracterizar más movimientos y orientaciones, ejecutar estabilidad prolongada y probar las recuperaciones del sensor en el montaje final. Esos ensayos requieren criterios y datos propios; no los damos por aprobados a partir de las pruebas de software.
### **3.4 Experimentación con un cliente BLE genérico**
En nRF Connect habilitamos las notificaciones de la característica de estado antes de escribir SIM como texto. El video del 19 de noviembre dura 76.796 s y muestra primero avisos deshabilitados; la secuencia útil aparece después de habilitarlos. Conservamos los intentos iniciales para no confundir una escritura sin suscripción con una prealerta recibida.
\[image\]
*Figura F3 1. Fotogramas de 60 y 74 s del video de nRF Connect. A la izquierda aparece S:4:PRE:13 y a la derecha S:4:ALERT:0, con notificaciones habilitadas. Fuente: grabación propia del 19 de noviembre de 2026.*
Comprobamos recepción de prealerta y alerta definitiva en un cliente genérico. Esta es una prueba de temporización y comunicación iniciada con SIM, sin movimiento del sensor. Los fotogramas no miden latencia de radio ni validan el detector físico. El estado R:OFF confirma que el detector permanece desactivado durante esta demostración.
### **3.4.1 Experimentación integrada con datos sintéticos**
Antes del ensayo físico ejecutamos REPLAY en la placa y conectamos nuestra app 0.4. La secuencia ficticia pasó por el algoritmo y después por la comunicación BLE; no usamos SIM para forzar directamente la prealerta. Conservamos el origen T para que la evidencia se distinga de un evento del sensor.
\[image\]
*Figura F3 2. Fotogramas de 6 y 14 s del video de 16.767 s. La app muestra Prealerta por datos sintéticos y después Cancelación confirmada por la placa. Fuente: grabación propia del 19 de noviembre de 2026.*
El resultado verifica el recorrido de lógica, notificación y cancelación para entradas conocidas. El audio fue confirmado al realizar la prueba. Los 3520 ms virtuales del patrón y los segundos de posición del video describen relojes distintos; no los utilizamos como una medición de desempeño inalámbrico.
### **3.4.2 Experimentación con lecturas del sensor real**
Instalamos app 0.5, activamos Ensayo físico suave y dejamos el montaje inmóvil hasta estimar el sesgo. Después desplazamos e inclinamos manualmente la base, sin golpes ni caídas. La grabación de 85.784 s muestra candidatos de aceleración, comprobación de reposo y la prealerta de origen físico suave. No todos los movimientos previos completaron la secuencia.
\[image\]
*Figura F3 3. Recortes de la ventana de SIDAM en los fotogramas de 63, 65 y 67 s. Se observa prealerta de ensayo físico suave, cancelación confirmada y regreso a vigilancia. Los recortes amplían la interfaz; conservamos el video original completo.*
Cancelar detiene ese evento y conserva el detector activo. Después de nuevos movimientos se observa otra prealerta hacia el final del video, sin que su resolución quede grabada. Al terminar cancelamos el evento pendiente y desactivamos detección; este último cierre fue confirmado de forma textual, sin una captura adicional.
El ensayo comprueba la integración con el sensor real usando el perfil reducido. No contamos con CSV o registro serial sincronizado de este movimiento para atribuirle amplitudes medidas o calcular latencia. 1.20 g y 30 grados/s son la configuración conocida, no valores extraídos del video. Tampoco mostramos aquí una validación física del perfil original.
### **3.5 Resultados e interpretación**
La adquisición breve con firmware 04 produjo 998 muestras válidas en una ventana de observación de 10 s. Entre primera y última muestra transcurrieron 9.99 s; el intervalo mediano fue 10 ms y el máximo 20 ms. La magnitud mediana de aceleración fue 1.02039 g, sin postura controlada. Esta captura comprueba recepción en ese intervalo; no mide estabilidad prolongada ni garantiza ausencia total de errores I2C.
\[image\]
*Figura F3 4. Distribución de intervalos del archivo adquisicion\_inicial\_04.csv. Calculamos cada intervalo restando marcas t\_ms consecutivas. La gráfica corresponde a la adquisición inicial de firmware 04, no al video del ensayo físico suave.*
Al reproducir fuera de línea las 1497 muestras del reposo\_02.csv de fase 2, equivalentes a 29.920 s entre extremos, obtuvimos cero eventos. Es una reutilización de datos reales anteriores, no una nueva prueba física de noviembre. Los sesgos estimados fueron aproximadamente 0.1924, 2.0630 y 0.3861 grados/s; son distintos de la media de toda la captura porque usamos el tramo inicial aceptado para estimar reposo.
La evidencia integrada muestra los siguientes resultados: lectura y avisos BLE en cliente genérico; recepción de PRE y ALERT al enviar SIM; prealerta y cancelación con entradas sintéticas; activación, cancelación y regreso a vigilancia con lecturas físicas en perfil suave. Las pruebas del temporizador respaldan 15 s como configuración y los videos muestran su evolución, sin una medición independiente de precisión temporal.
Compilamos firmware 06 y app 0.5 y pasaron las pruebas C y Java. La revisión estática Android terminó con 0 errores y 48 advertencias; no la describimos como una revisión sin avisos. Tras la carga recibimos 298 filas físicas CSV durante aproximadamente 3 s sin activar el detector. Estas verificaciones son distintas de la demostración filmada.
### **3.6 Conclusiones limitaciones y trabajo posterior**
Completamos una integración de laboratorio que transforma lecturas de movimiento en una prealerta cancelable recibida por Android. La cancelación requiere respuesta de la placa y la cuenta permanece bajo su control. La demostración en nRF Connect cubre además la consulta de estados en una app genérica. El resultado corresponde al alcance adaptado de esta fase, con aviso y cancelación en el teléfono.
#### **Comparación con la versión previa y otras aproximaciones**
En fase 2 solo adquiríamos y visualizábamos aceleración y giro; ahora agregamos una decisión temporal y comunicación bidireccional. Frente al aviso artificial TEST\_EVENT de la primera práctica BLE, el ensayo físico usa datos del sensor y conserva su procedencia. La lógica secuencial exige más condiciones que un umbral aislado, pero sin un conjunto etiquetado no podemos afirmar que reduzca falsos positivos en una proporción determinada.
SisFall ofrece un conjunto publicado de caídas y movimientos humanos para investigación (Sucerquia et al., 2017). Sirve como referencia metodológica para separar movimientos cotidianos y eventos etiquetados; no lo usamos para entrenar ni evaluar este prototipo. Por las diferencias de posición y montaje, tampoco trasladamos sus resultados a un casco ni comparamos precisiones numéricas.
#### **Limitaciones encontradas**
Probamos físicamente umbrales reducidos, no accidentes ni el perfil original. No medimos alcance de 10 m, latencia menor de 3 s, tasa de falsas alarmas o estabilidad prolongada. La cancelación depende de una app en primer plano y de su enlace; no existe pulsador autónomo. La reconexión demostrada es manual. La conexión BLE de laboratorio carece de autenticación y las notificaciones no equivalen a un protocolo de confirmación de recepción de emergencias.
El prototipo sigue sobre protoboard y USB. No validamos batería, carcasa, fijación al casco, intercomunicador ni ejecución con pantalla bloqueada. No realizamos llamadas. El periodo nominal y el filtrado interno limitan la interpretación de picos breves. Estos límites impiden utilizarlo como sistema de seguridad para circulación.
#### **Mejoras y cierre de la entrega**
La siguiente integración requiere sujeción de componentes, alimentación protegida, tratamiento de enlace perdido y pruebas de uso prolongado. Proponemos medir señales y tiempos sincronizados, registrar varias repeticiones y revisar activaciones no deseadas antes de modificar umbrales. Las llamadas y la operación en segundo plano requieren un incremento propio de la app y pruebas específicas.
Conservamos código, instaladores y evidencia completa en el proyecto SIDAM. La rama fase-3 contiene el desarrollo de este avance; la etiqueta fase-2 conserva la base anterior. Los archivos docs/06\_bitacora\_fase3.md y docs/07 a docs/11 detallan procedimientos; evidencias/fase3 agrupa registros, capturas y videos. Estas rutas son carpetas del repositorio, no nombres de pruebas que el lector deba memorizar.
## **Referencias bibliográficas**
Equipo SIDAM. (2026). *SIDAM: firmware, herramientas y evidencias de fase 2* (versión fase-2) \[Código fuente y conjunto de datos\]. GitHub. <https://github.com/Julian-Darkstar/sidam/tree/fase-2>
Espressif Systems. (s.f.-a). *ESP32-C3 series datasheet*. <https://documentation.espressif.com/esp32-c3_datasheet_en.html>
Espressif Systems. (s.f.-b). *Inter-Integrated Circuit (I2C): ESP32-C3*. ESP-IDF Programming Guide. Recuperado el 16 de octubre de 2026, de <https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/i2c.html>
Espressif Systems. (s.f.-c). *MPU6050 driver component* (versión 1.2.1) \[Software\]. ESP Component Registry. <https://components.espressif.com/components/espressif/mpu6050/versions/1.2.1/readme>
Gómez, C., Oller, J., & Paradells, J. (2012). Overview and evaluation of Bluetooth low energy: An emerging low-power wireless technology. *Sensors, 12*(9), 11734–11753. <https://doi.org/10.3390/s120911734>
Instituto Nacional de Estadística y Geografía. (s.f.). *Accidentes de Tránsito Terrestre en Zonas Urbanas y Suburbanas (ATUS)*. Recuperado el 16 de octubre de 2026, de <https://www.inegi.org.mx/programas/accidentes/>
NXP Semiconductors. (2021, 1 de octubre). *I2C-bus specification and user manual* (UM10204, Rev. 7.0). <https://cache.nxp.com/docs/en/user-guide/UM10204.pdf>
Organización Mundial de la Salud. (2023, 13 de diciembre). *Despite notable progress, road safety remains urgent global issue*. <https://www.who.int/news/item/13-12-2023-despite-notable-progress-road-safety-remains-urgent-global-issue>
Organización Mundial de la Salud. (2026, 20 de julio). *Road traffic injuries*. <https://www.who.int/news-room/fact-sheets/detail/road-traffic-injuries>
Sucerquia, A., López, J. D., & Vargas-Bonilla, J. F. (2017). SisFall: A fall and movement dataset. *Sensors, 17*(1), artículo 198. <https://doi.org/10.3390/s17010198>
TDK InvenSense. (s.f.). *MPU-6500 register map and descriptions* (RM-MPU-6500A-00). <https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6500-Register-Map2.pdf>
Android Developers. (s. f.-a). Connect to a GATT server. https://developer.android.com/develop/connectivity/bluetooth/ble/connect-gatt-server
Android Developers. (s. f.-b). Bluetooth permissions. https://developer.android.com/develop/connectivity/bluetooth/bt-permissions
Android Developers. (s. f.-c). Manage audio focus. https://developer.android.com/media/optimize/audio-focus
Espressif Systems. (s. f.-d). Bluetooth LE overview for ESP32-C3. ESP-IDF Programming Guide. https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/ble/overview.html
Nordic Semiconductor. (s. f.). nRF Connect for Mobile. https://www.nordicsemi.com/Products/Development-tools/nRF-Connect-for-mobile
Equipo SIDAM. (2026). SIDAM fase 3 Algoritmo de detección e interfaz BLE \[Código fuente, aplicación Android y evidencias experimentales\]. GitHub. https://github.com/Julian-Darkstar/sidam/tree/fase-3

