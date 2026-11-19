"""Prepara el avance integrado y bloques para actualizar el documento compartido."""
from pathlib import Path
import json,csv,collections,copy
from PIL import Image,ImageDraw,ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt,Inches,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
blocks=[]
def b(text,kind='p',**kw):blocks.append(dict(text=text,kind=kind,**kw))
def page(text):b(text,'h3',newpage=True)
def sub(text):b(text,'h4')
def code(text):b(text,'code')
def fig(path,caption,width=450):b('', 'image',path=str(OUT/path),width=width);b(caption,'caption')
def pair(paths,out,height=1000):
 ims=[]
 for path in paths:
  im=Image.open(ROOT/path).convert('RGB');im=im.crop((0,210,576,1130)) if out=='nrf_prealerta_alerta.png' else im;im=im.resize((round(im.width*height/im.height),height));ims.append(im)
 canvas=Image.new('RGB',(sum(i.width for i in ims)+50*(len(ims)-1),height),'white');x=0
 for im in ims:canvas.paste(im,(x,0));x+=im.width+50
 canvas.save(OUT/out)
pair(['evidencias/fase3/nrf_prealerta/prealerta_60s.png','evidencias/fase3/nrf_prealerta/alerta_74s.png'],'nrf_prealerta_alerta.png',1100)
pair(['evidencias/fase3/prueba_integrada_sintetica/android_prealerta_sintetica_20261119.png','evidencias/fase3/prueba_integrada_sintetica/android_cancelacion_sintetica_20261119.png'],'ensayo_sintetico.png',1000)
# Recortes documentales de la ventana flotante del telefono; originales intactos.
ims=[]
for fname in ['prealerta_63s.png','cancelacion_65s.png','vigilancia_67s.png']:
 im=Image.open(ROOT/'evidencias/fase3/ensayo_fisico_suave'/fname).convert('RGB').crop((350,154,568,505));ims.append(im.resize((436,702)))
canvas=Image.new('RGB',(1368,702),'white')
for k,im in enumerate(ims):canvas.paste(im,(k*466,0))
canvas.save(OUT/'secuencia_fisica.png')
im=Image.open(ROOT/'evidencias/fase3/ensayo_fisico_suave/prealerta_63s.png').convert('RGB').crop((0,154,350,850));im.save(OUT/'montaje_noviembre.png')
rows=list(csv.DictReader((ROOT/'evidencias/fase3/detector/adquisicion_inicial_04.csv').open()))
t=[float(r['t_ms']) for r in rows];counts=collections.Counter(round(t[i]-t[i-1],3) for i in range(1,len(t)))
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans'})
f,ax=plt.subplots(figsize=(7,2.8));xs=list(sorted(counts));bars=ax.bar([str(x) for x in xs],[counts[x] for x in xs],color='#465661',width=.5)
for bar,x in zip(bars,xs):ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+max(counts.values())*.035,str(counts[x]),ha='center')
ax.set_ylim(0,max(counts.values())*1.2);ax.set_xlabel('Intervalo entre muestras válidas (ms)');ax.set_ylabel('Número de intervalos');ax.spines[['top','right']].set_visible(False);f.tight_layout();f.savefig(OUT/'intervalos_adquisicion.png',dpi=180);plt.close(f)
(OUT/'datos_grafica.json').write_text(json.dumps({'muestras':len(rows),'intervalos_ms':counts},indent=2))
# Inicio de fase 3, antes de referencias del documento existente.
b('Fase 3 Algoritmo de detección e interfaz BLE','h2',newpage=True)
b('Avance experimental al 19 de noviembre de 2026','h3')
b('Integramos la adquisición inercial de la fase 2 con un detector de secuencias, una prealerta cancelable y comunicación Bluetooth con el teléfono. Comprobamos el intercambio con nRF Connect y desarrollamos una app Android que muestra el estado y reproduce el aviso. El ensayo con el sensor real activó la prealerta con parámetros reducidos y permitió cancelarla. Este resultado comprueba la integración de laboratorio; no acredita detección de accidentes reales.')
b('3.1 Planteamiento de la solución','h3')
b('Buscamos convertir las lecturas del sensor en un aviso que podamos revisar y cancelar antes de confirmar la alerta. Una aceleración alta aislada no basta para tomar esa decisión: combinamos aceleración, giro y reposo posterior. La placa decide el estado y conserva el reloj; el teléfono presenta el aviso y solicita la cancelación.')
b('Seguimos un desarrollo incremental. Primero probamos lectura y escritura BLE; después añadimos notificaciones, audio, ventana de cancelación y detector. Verificamos la lógica con datos controlados antes de pasar al sensor real. En cada incremento conservamos código, registros y evidencia de la prueba para identificar qué versión produjo cada resultado.')
b('El anteproyecto ubicaba esta fase del 12 de octubre al 6 de noviembre. Ejecutamos los incrementos aquí documentados el 16 y el 19 de noviembre de 2026. Conservamos el cronograma original y registramos las fechas reales, sin presentar una ejecución posterior como si se hubiera realizado dentro del plazo previsto.')
sub('Adaptaciones respecto al anteproyecto')
b('Sustituimos el zumbador por audio generado en Android y usamos cancelación en pantalla. No conectamos pulsador ni zumbador. Además del escáner BLE genérico previsto, elaboramos una app propia de pruebas. La ventana elegida es de 15 s. Separamos ese plazo de la duración del reconocimiento y del envío inalámbrico: esperar la cancelación impide interpretar la alerta definitiva como un envío anterior al vencimiento.')
b('En esta entrega trabajamos con alimentación USB y uso de la app en primer plano. Las llamadas al contacto de emergencia, el funcionamiento autónomo con batería y el montaje definitivo en casco quedan fuera de la demostración presentada.')
page('3.2 Elaboración del sistema')
sub('Montaje y adquisición')
b('Reutilizamos la ESP32-C3 SuperMini y el módulo vendido como MPU6050. La lectura WHO_AM_I del registro 0x75 devuelve 0x70, correspondiente a MPU6500; por eso identificamos el sensor por su respuesta electrónica y no solamente por la etiqueta comercial. Utilizamos ESP-IDF v6.1-beta1 y firmware en C; las propiedades del sensor y el enlace BLE se apoyan en TDK InvenSense y Espressif Systems, citados al final.')
b('Conectamos 3V3 a VCC, GND a GND, GPIO4 a SDA, GPIO5 a SCL y AD0 a tierra. SDA lleva los datos y SCL el reloj de I2C, configurado a 100 kHz. La dirección observada es 0x68. Estos números de GPIO corresponden a la configuración del firmware y no a los nombres I2C predeterminados de todos los diagramas de la placa.')
b('Ampliamos los rangos a ±8 g y ±1000 grados/s. Convertimos aceleración dividiendo el valor crudo entre 4096 y giro entre 32.8, según las escalas del MPU6500. g expresa aceleración respecto a la gravedad y grados/s expresa velocidad angular. Configuramos un periodo nominal de 10 ms, equivalente a 100 muestras por segundo. La ejecución de tareas y la salida serial pueden alterar el intervalo real, por lo que lo revisamos en las capturas.')
b('El detector recibe unidades físicas antes del filtro EMA de visualización. EMA, media móvil exponencial, conserva alfa 0.2 para suavizar las gráficas; no usamos su salida para decidir el pico. El sensor mantiene su filtrado interno, por lo que la señal recibida tampoco es una medida ideal sin acondicionamiento. El flujo CSV conserva 19 campos y solo contiene lecturas físicas válidas.')
code('ax_g = ax_raw / 4096.0f;\ngx_dps = gx_raw / 32.8f;\nfiltrado = 0.2f * actual + 0.8f * anterior;')
b('Expresiones equivalentes a la conversión y al EMA de firmware/main/sidam.c. Los valores crudos de esta fase deben interpretarse con estas escalas, no con las escalas de ±2 g y ±250 grados/s usadas en fase 2.','caption')
b('Conservamos la captura continua en la computadora: limitar la ventana visible no termina el muestreo ni recorta el CSV. El usuario detiene la captura cuando necesita concluirla.')
page('3.2.1 Algoritmo de aceleración giro y reposo')
b('Implementamos el detector en sidam_detector.c, separado de Bluetooth y de la pantalla. Así podemos probar la decisión con señales conocidas y volver a usar el mismo código al adquirir datos reales. Trabajamos con la magnitud del vector de aceleración y la del giro corregido. La magnitud de aceleración incluye la gravedad: en reposo esperamos cerca de 1 g, cualquiera que sea la orientación de la placa.')
sub('Estimación de sesgo y validación de datos')
b('Al activar, exigimos al menos 200 muestras y 1.9 s de reposo. La aceleración debe quedar entre 0.85 y 1.15 g y el giro sin corregir por debajo de 10 grados/s. También limitamos su dispersión: desviación estándar de cada eje de giro hasta 1.5 grados/s y de la magnitud de aceleración hasta 0.03 g. Si el montaje se mueve, reiniciamos la estimación. El promedio de giro en reposo se resta después a cada eje como sesgo; no calibramos con ello la aceleración.')
b('Rechazamos datos no finitos y tiempos no crecientes. Una separación mayor de 50 ms entre muestras obliga a recalibrar; la ausencia de lectura válida durante más de 100 ms informa falta de datos. También descartamos valores próximos al límite de rango: 7.9 g o 990 grados/s en cualquier componente. Estas condiciones evitan tratar una lectura incompleta o saturada como un pico medido correctamente.')
sub('Secuencia para iniciar la prealerta')
b('Abrimos un candidato al alcanzar el umbral de aceleración. Exigimos giro suficiente dentro de los primeros 1.5 s y luego 1.5 s continuos de reposo. Para el reposo final pedimos magnitud de 0.85 a 1.15 g, giro corregido menor de 8 grados/s y cambio entre vectores consecutivos de aceleración menor de 0.06 g. El candidato caduca a los 5 s. Al reconocerlo imponemos una pausa de 10 s antes de otra secuencia.')
code('if (d->stage == DET_READY) {\n if (a >= (d->soft_profile ? SIDAM_SOFT_IMPACT_G\n                         : SIDAM_IMPACT_G)) {\n  d->stage = DET_IMPACT;\n  d->impact_ms = ms;\n  d->rotated = w >= (d->soft_profile\n    ? SIDAM_SOFT_ROTATION_DPS : SIDAM_ROTATION_DPS);\n  d->quiet_active = false;\n }\n return false;\n}')
b('Fragmento de sidam_detector_feed, reformateado para lectura. a es magnitud de aceleración, w magnitud del giro corregido y ms el tiempo de la muestra. Abrir candidato devuelve falso: aún no se ha completado el patrón.','caption')
page('3.2.2 Perfiles y procedencia de cada evento')
b('Conservamos dos perfiles de movimiento. El original exige aceleración de al menos 3.0 g y giro de al menos 120 grados/s. Para comprobar el montaje sin golpes ni caídas añadimos un ensayo físico suave de 1.20 g y 30 grados/s. Ambos conservan los mismos tiempos y criterios de reposo. Los parámetros son decisiones experimentales de ingeniería; no son umbrales médicos ni valores validados para accidentes.')
b('Al arrancar dejamos el detector desactivado. ARM_SOFT activa el ensayo suave; ARM conserva el perfil original para uso técnico. DISARM desactiva el detector y no cancela una prealerta ya iniciada. Cambiar perfil reinicia la estimación de sesgo. Las recuperaciones por datos faltantes, ruido o saturación conservan el perfil elegido.')
sub('Cómo distinguimos las pruebas')
b('S identifica una prealerta iniciada directamente con SIM; sirve para probar temporización y comunicación sin sensor. T identifica la secuencia sintética procesada por una instancia del mismo detector en la placa. E identifica lecturas del sensor real con los umbrales reducidos. D queda reservado al sensor real con el perfil original. Conservamos el origen al cancelar, vencer y consultar el estado después de reconectar.')
b('La prueba REPLAY utiliza datos ficticios de reposo, aceleración de 3.5 g y giro de 150 grados/s, seguidos de reposo. El reconocimiento ocurre al procesar la muestra 353, a 3520 ms virtuales. Esos tiempos pertenecen a la secuencia de prueba; no miden latencia Bluetooth. Las muestras artificiales no se insertan en el CSV del sensor ni se usan para corregir su sesgo.')
sub('Concurrencia y errores')
b('La tarea de adquisición entrega cambios de estado y eventos a una cola de FreeRTOS. El proceso BLE los publica sin ejecutar toda la adquisición dentro de una llamada de radio. Una generación de configuración permite ignorar mensajes pendientes de una activación anterior. Esto evita atribuir a un perfil nuevo un resultado calculado antes del cambio.')
b('REPLAY requiere vigilancia, detector físico desactivado y suscripción de estado. Se detiene si desconectamos o deshabilitamos los avisos antes del reconocimiento. Si excede diez segundos reales o termina sin patrón, informa fallo y no fuerza la prealerta. Una vez iniciada la prealerta, perder conexión no cancela su reloj.')
b('Estos incrementos están implementados en C y Java. No incorporamos una rutina escrita por nosotros en ensamblador ni la presentamos como parte del código desarrollado. La separación en módulos facilita revisar y probar la lógica independientemente del hardware.')
page('3.2.3 Estados de prealerta y comunicación Bluetooth')
b('La ESP32 controla vigilancia, prealerta, cancelación y alerta. Tras un reconocimiento inicia una ventana real de 15 s. Si acepta CANCEL con el identificador vigente antes del vencimiento, publica cancelación y, después de 2 s, vuelve a vigilancia. Una cancelación tardía no revierte una alerta. Al vencer, conserva alerta hasta aceptar RESET con el mismo identificador; así la pantalla puede recuperar el resultado después de una desconexión.')
code('sidam_prealert_update(s, now);\nif (s->phase != SIDAM_PRE) return false;\ns->phase = SIDAM_CANCELLED;\ns->deadline_ms = now + 2000;')
b('Extracto de la rama de cancelación de sidam_prealert_command. Antes de estas líneas validamos el comando y su identificador. Evaluar primero el reloj evita aceptar una cancelación que llegó después del plazo.','caption')
b('Usamos BLE, Bluetooth de bajo consumo, para transmitir mensajes pequeños; el audio no viaja desde la ESP32. Mediante GATT organizamos un servicio con características, que son datos con operaciones de lectura, escritura o notificación. Una notificación actualiza el teléfono después de suscribirse; una lectura consulta el valor cuando el cliente lo solicita (Espressif Systems, s. f.-d; Android Developers, s. f.-a).')
b('Servicio propio: 7a1d0001-8e10-4b7c-a321-19d8c0f2b601. Estado de prealerta: 7a1d0002-8e10-4b7c-a321-19d8c0f2b601, con lectura y notificación. Comandos: 7a1d0003-8e10-4b7c-a321-19d8c0f2b601, con escritura. Estado del detector: 7a1d0004-8e10-4b7c-a321-19d8c0f2b601, con lectura y notificación. Los números 0002, 0003 y 0004 forman parte del inicio de cada UUID, identificador único de la característica.')
b('Un mensaje S:4:PRE:15 significa origen SIM, evento número 4, prealerta y 15 segundos restantes. S:4:ALERT:0 conserva el evento y señala plazo agotado. En un ensayo físico suave el primer campo es E. Los estados del detector usan R:, por ejemplo R:OFF para desactivado y R:E_READY para ensayo suave preparado. El descriptor 0x2902 habilita avisos en la conexión actual.')
b('Solicitar TEST genera un aviso de diagnóstico TEST_EVENT:n; no equivale a un evento del sensor. Leer, aceptar una escritura y recibir un aviso son comprobaciones distintas. La conexión de laboratorio no utiliza vinculación autenticada y no transporta órdenes de llamada ni datos de contacto.')
page('3.2.4 Aplicación Android y aviso sonoro')
b('Desarrollamos una pantalla de pruebas en español con Java y Android Views. La versión actual es 0.5 ensayo físico, para el Xiaomi 12 Lite con Android 14 y firmware fase-3-ensayo-06. Conservamos los instaladores anteriores para identificar las versiones de las capturas. El logo aprobado aparece en la app; la práctica independiente de Bluetooth documenta el incremento anterior y se conserva por separado.')
b('Primero solicitamos los permisos Bluetooth de Android, buscamos SIDAM-F3 y conectamos. Después habilitamos los avisos de las dos características y leemos sus estados en orden. No activamos el detector automáticamente al abrir la pantalla. El usuario elige el ensayo; durante una operación pendiente bloqueamos comandos incompatibles y manejamos el tiempo de espera.')
code('case "PRE":\n stateText.setText("Prealerta de ensayo físico suave");\n break;\n// Al pulsar Estoy bien, enviamos el evento vigente:\nwriteStateCommand("CANCEL:" + currentState.id);')
b('Extracto ilustrativo del manejo de pantalla y de la acción de cancelación en MainActivity.java. El código completo selecciona la etiqueta según el origen E, D, T o S y muestra los segundos enviados por la placa. Pulsar el botón no declara éxito: esperamos el estado CANCEL devuelto por la ESP32.','caption')
b('Reproducimos el sonido localmente con MediaPlayer y atributos de uso multimedia. Android elige la salida según la ruta de audio activa del teléfono; no establecemos conexión de audio entre ESP32 e intercomunicador. Durante la prealerta repetimos el aviso. Al vencer reproducimos un aviso de 4 s; la alerta visual permanece hasta finalizar el ensayo. Detener sonido solo silencia la app y no cancela la prealerta.')
b('Al abandonar la pantalla detenemos sonido y conexión. La placa puede continuar su cuenta. La reconexión manual lee el estado conservado; no representa servicio en segundo plano ni recuperación automática. También detenemos audio y solicitamos estado si dejan de llegar actualizaciones durante la prealerta. Los mensajes inválidos y los eventos de diagnóstico repetidos no abren una alerta nueva.')
b('La app no realiza llamadas. No validamos ejecución con pantalla bloqueada ni salida por intercomunicador. El funcionamiento del sonido fue confirmado durante los ensayos previos; los fotogramas del ensayo físico documentan los estados visuales y no constituyen una medición de audio.')
page('3.3 Revisión y plan de pruebas')
b('Revisamos por separado la decisión del detector, el temporizador, el protocolo y el comportamiento en hardware. Conservamos pruebas automatizadas repetibles y ensayos en teléfono. Una compilación correcta verifica construcción del programa; no demuestra por sí sola recepción Bluetooth ni respuesta física al movimiento.')
sub('Pruebas repetibles ejecutadas')
b('Detector: verificamos sesgo, reposo, secuencia positiva sintética, giro aislado, aceleración sin giro, falta de reposo final, pausa entre eventos, huecos de lectura, saturación, datos no finitos y tiempos repetidos. Para el perfil suave, una señal ficticia de 1.25 g y giro corregido de 40 grados/s activa únicamente ese perfil. Comprobamos que la recuperación conserva la selección de perfil.')
b('Temporizador: revisamos inicio, vencimiento, cancelación, reintentos, identificadores antiguos y reinicio. Verificamos que los orígenes S, D, T y E permanezcan separados. Los casos Java revisan mensajes válidos e inválidos, rangos de segundos e identificadores y reconocimiento de eventos. Los registros se conservan en las carpetas de evidencia de cada incremento.')
sub('Pruebas físicas y criterio de aceptación')
b('Enlace BLE: aceptamos lectura y respuesta en nRF Connect, escritura de un comando y recepción de avisos distintos. Prealerta: aceptamos actualización visible de cuenta y cancelación confirmada por la placa. Vencimiento: esperamos ALERT sin generar una llamada. Reconexión: verificamos que una lectura manual recupere el resultado conservado. Detector físico suave: esperamos origen E después de movimiento manual y cancelación confirmada, sin impactos al montaje.')
b('Registramos reposo y movimientos suaves sin alerta como observación comunicada durante la versión 0.3, sin cronometraje ni registro serial sincronizado. Los videos posteriores complementan esa observación con la activación del perfil reducido. Ninguno de esos ensayos permite estimar una tasa de falsos positivos o sensibilidad general.')
sub('Correcciones y verificación pendiente')
b('Corregimos el rechazo inicial de identidad al reconocer el MPU6500; separamos la señal del detector de EMA; distinguimos origen del evento; condicionamos la confirmación de cancelación a la respuesta de la placa y mantuvimos el estado al reconectar. Ajustamos el ensayo físico por separado para evitar intentar alcanzar los umbrales originales con el montaje en protoboard.')
b('Queda por medir latencia con registros sincronizados, caracterizar más movimientos y orientaciones, ejecutar estabilidad prolongada y probar las recuperaciones del sensor en el montaje final. Esos ensayos requieren criterios y datos propios; no los damos por aprobados a partir de las pruebas de software.')
page('3.4 Experimentación con un cliente BLE genérico')
b('En nRF Connect habilitamos las notificaciones de la característica de estado antes de escribir SIM como texto. El video del 19 de noviembre dura 76.796 s y muestra primero avisos deshabilitados; la secuencia útil aparece después de habilitarlos. Conservamos los intentos iniciales para no confundir una escritura sin suscripción con una prealerta recibida.')
fig('nrf_prealerta_alerta.png','Figura F3 1. Fotogramas de 60 y 74 s del video de nRF Connect. A la izquierda aparece S:4:PRE:13 y a la derecha S:4:ALERT:0, con notificaciones habilitadas. Fuente: grabación propia del 19 de noviembre de 2026.',width=450)
b('Comprobamos recepción de prealerta y alerta definitiva en un cliente genérico. Esta es una prueba de temporización y comunicación iniciada con SIM, sin movimiento del sensor. Los fotogramas no miden latencia de radio ni validan el detector físico. El estado R:OFF confirma que el detector permanece desactivado durante esta demostración.')
page('3.4.1 Experimentación integrada con datos sintéticos')
b('Antes del ensayo físico ejecutamos REPLAY en la placa y conectamos nuestra app 0.4. La secuencia ficticia pasó por el algoritmo y después por la comunicación BLE; no usamos SIM para forzar directamente la prealerta. Conservamos el origen T para que la evidencia se distinga de un evento del sensor.')
fig('ensayo_sintetico.png','Figura F3 2. Fotogramas de 6 y 14 s del video de 16.767 s. La app muestra Prealerta por datos sintéticos y después Cancelación confirmada por la placa. Fuente: grabación propia del 19 de noviembre de 2026.',width=330)
b('El resultado verifica el recorrido de lógica, notificación y cancelación para entradas conocidas. El audio fue confirmado al realizar la prueba. Los 3520 ms virtuales del patrón y los segundos de posición del video describen relojes distintos; no los utilizamos como una medición de desempeño inalámbrico.')
page('3.4.2 Experimentación con lecturas del sensor real')
b('Instalamos app 0.5, activamos Ensayo físico suave y dejamos el montaje inmóvil hasta estimar el sesgo. Después desplazamos e inclinamos manualmente la base, sin golpes ni caídas. La grabación de 85.784 s muestra candidatos de aceleración, comprobación de reposo y la prealerta de origen físico suave. No todos los movimientos previos completaron la secuencia.')
fig('secuencia_fisica.png','Figura F3 3. Recortes de la ventana de SIDAM en los fotogramas de 63, 65 y 67 s. Se observa prealerta de ensayo físico suave, cancelación confirmada y regreso a vigilancia. Los recortes amplían la interfaz; conservamos el video original completo.',width=450)
b('Cancelar detiene ese evento y conserva el detector activo. Después de nuevos movimientos se observa otra prealerta hacia el final del video, sin que su resolución quede grabada. Al terminar cancelamos el evento pendiente y desactivamos detección; este último cierre fue confirmado de forma textual, sin una captura adicional.')
b('El ensayo comprueba la integración con el sensor real usando el perfil reducido. No contamos con CSV o registro serial sincronizado de este movimiento para atribuirle amplitudes medidas o calcular latencia. 1.20 g y 30 grados/s son la configuración conocida, no valores extraídos del video. Tampoco mostramos aquí una validación física del perfil original.')
page('3.5 Resultados e interpretación')
b('La adquisición breve con firmware 04 produjo 998 muestras válidas en una ventana de observación de 10 s. Entre primera y última muestra transcurrieron 9.99 s; el intervalo mediano fue 10 ms y el máximo 20 ms. La magnitud mediana de aceleración fue 1.02039 g, sin postura controlada. Esta captura comprueba recepción en ese intervalo; no mide estabilidad prolongada ni garantiza ausencia total de errores I2C.')
fig('intervalos_adquisicion.png','Figura F3 4. Distribución de intervalos del archivo adquisicion_inicial_04.csv. Calculamos cada intervalo restando marcas t_ms consecutivas. La gráfica corresponde a la adquisición inicial de firmware 04, no al video del ensayo físico suave.',width=450)
b('Al reproducir fuera de línea las 1497 muestras del reposo_02.csv de fase 2, equivalentes a 29.920 s entre extremos, obtuvimos cero eventos. Es una reutilización de datos reales anteriores, no una nueva prueba física de noviembre. Los sesgos estimados fueron aproximadamente 0.1924, 2.0630 y 0.3861 grados/s; son distintos de la media de toda la captura porque usamos el tramo inicial aceptado para estimar reposo.')
b('La evidencia integrada muestra los siguientes resultados: lectura y avisos BLE en cliente genérico; recepción de PRE y ALERT al enviar SIM; prealerta y cancelación con entradas sintéticas; activación, cancelación y regreso a vigilancia con lecturas físicas en perfil suave. Las pruebas del temporizador respaldan 15 s como configuración y los videos muestran su evolución, sin una medición independiente de precisión temporal.')
b('Compilamos firmware 06 y app 0.5 y pasaron las pruebas C y Java. La revisión estática Android terminó con 0 errores y 48 advertencias; no la describimos como una revisión sin avisos. Tras la carga recibimos 298 filas físicas CSV durante aproximadamente 3 s sin activar el detector. Estas verificaciones son distintas de la demostración filmada.')
page('3.6 Conclusiones limitaciones y trabajo posterior')
b('Completamos una integración de laboratorio que transforma lecturas de movimiento en una prealerta cancelable recibida por Android. La cancelación requiere respuesta de la placa y la cuenta permanece bajo su control. La demostración en nRF Connect cubre además la consulta de estados en una app genérica. El resultado corresponde al alcance adaptado de esta fase, con aviso y cancelación en el teléfono.')
sub('Comparación con la versión previa y otras aproximaciones')
b('En fase 2 solo adquiríamos y visualizábamos aceleración y giro; ahora agregamos una decisión temporal y comunicación bidireccional. Frente al aviso artificial TEST_EVENT de la primera práctica BLE, el ensayo físico usa datos del sensor y conserva su procedencia. La lógica secuencial exige más condiciones que un umbral aislado, pero sin un conjunto etiquetado no podemos afirmar que reduzca falsos positivos en una proporción determinada.')
b('SisFall ofrece un conjunto publicado de caídas y movimientos humanos para investigación (Sucerquia et al., 2017). Sirve como referencia metodológica para separar movimientos cotidianos y eventos etiquetados; no lo usamos para entrenar ni evaluar este prototipo. Por las diferencias de posición y montaje, tampoco trasladamos sus resultados a un casco ni comparamos precisiones numéricas.')
sub('Limitaciones encontradas')
b('Probamos físicamente umbrales reducidos, no accidentes ni el perfil original. No medimos alcance de 10 m, latencia menor de 3 s, tasa de falsas alarmas o estabilidad prolongada. La cancelación depende de una app en primer plano y de su enlace; no existe pulsador autónomo. La reconexión demostrada es manual. La conexión BLE de laboratorio carece de autenticación y las notificaciones no equivalen a un protocolo de confirmación de recepción de emergencias.')
b('El prototipo sigue sobre protoboard y USB. No validamos batería, carcasa, fijación al casco, intercomunicador ni ejecución con pantalla bloqueada. No realizamos llamadas. El periodo nominal y el filtrado interno limitan la interpretación de picos breves. Estos límites impiden utilizarlo como sistema de seguridad para circulación.')
sub('Mejoras y cierre de la entrega')
b('La siguiente integración requiere sujeción de componentes, alimentación protegida, tratamiento de enlace perdido y pruebas de uso prolongado. Proponemos medir señales y tiempos sincronizados, registrar varias repeticiones y revisar activaciones no deseadas antes de modificar umbrales. Las llamadas y la operación en segundo plano requieren un incremento propio de la app y pruebas específicas.')
b('Conservamos código, instaladores y evidencia completa en el proyecto SIDAM. La rama fase-3 contiene el desarrollo de este avance; la etiqueta fase-2 conserva la base anterior. Los archivos docs/06_bitacora_fase3.md y docs/07 a docs/11 detallan procedimientos; evidencias/fase3 agrupa registros, capturas y videos. Estas rutas son carpetas del repositorio, no nombres de pruebas que el lector deba memorizar.')
refs=[
'Android Developers. (s. f.-a). Connect to a GATT server. https://developer.android.com/develop/connectivity/bluetooth/ble/connect-gatt-server',
'Android Developers. (s. f.-b). Bluetooth permissions. https://developer.android.com/develop/connectivity/bluetooth/bt-permissions',
'Android Developers. (s. f.-c). Manage audio focus. https://developer.android.com/media/optimize/audio-focus',
'Espressif Systems. (s. f.-d). Bluetooth LE overview for ESP32-C3. ESP-IDF Programming Guide. https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/ble/overview.html',
'Nordic Semiconductor. (s. f.). nRF Connect for Mobile. https://www.nordicsemi.com/Products/Development-tools/nRF-Connect-for-mobile',
'Equipo SIDAM. (2026). SIDAM fase 3 Algoritmo de detección e interfaz BLE [Código fuente, aplicación Android y evidencias experimentales]. GitHub. https://github.com/Julian-Darkstar/sidam/tree/fase-3'
]
# Corregir autoría de SisFall según DOI y referencia bibliográfica ya presente.
blocks=[dict(x,text=x['text'].replace('separamos','separamos')) for x in blocks]
(OUT/'bloques_informe.json').write_text(json.dumps({'blocks':blocks,'refs':refs},ensure_ascii=False,indent=2))
# Copia local integrada, conservando portada, fases anteriores, tablas e imágenes.
doc=Document(OUT/'fuente_fase2.docx');refp=next(p for p in doc.paragraphs if p.text=='Referencias bibliográficas');anchor=refp._p
for x in blocks:
 q=doc.add_paragraph();anchor.addprevious(q._p)
 kind=x['kind'];q.paragraph_format.space_after=Pt(7);q.paragraph_format.line_spacing=1.06
 q.paragraph_format.keep_with_next=False;q.paragraph_format.keep_together=False
 if x.get('newpage'):q.paragraph_format.page_break_before=True
 if kind.startswith('h'):
  q.style='Heading '+str({'h2':2,'h3':3,'h4':4}[kind]);q.paragraph_format.keep_with_next=True
  q.paragraph_format.space_before=Pt(7);r=q.add_run(x['text']);r.bold=True;r.font.size=Pt({'h2':17,'h3':14,'h4':12}[kind])
 elif kind=='image':
  q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.keep_with_next=True;q.add_run().add_picture(x['path'],width=Pt(x['width']))
 else:
  r=q.add_run(x['text']);r.font.size=Pt(9 if kind in ['caption','code'] else 11.5)
  if kind=='code':r.font.name='Courier New';q.paragraph_format.line_spacing=1;q.paragraph_format.keep_together=True
  if kind=='caption':r.italic=True
 for r in q.runs:r.font.color.rgb=RGBColor(0,0,0)
for ref in refs:
 q=doc.add_paragraph(ref);q.paragraph_format.space_after=Pt(7);q.paragraph_format.keep_together=True
 for r in q.runs:r.font.size=Pt(10.5)
for q in doc.paragraphs:
 for r in q.runs:
  if 'SIDAM · Informe de avance — Fase 2' in r.text:r.text=r.text.replace('SIDAM · Informe de avance — Fase 2','SIDAM Informe de avance Fases 2 y 3')
  if '[ 16 /10/ 2026 ]' in r.text:r.text=r.text.replace('[ 16 /10/ 2026 ]','19 de noviembre de 2026')
(OUT/'bloques.json').write_text(json.dumps({'blocks':blocks,'refs':refs},ensure_ascii=False,indent=2))
# El historial de fase 2 permanece fechado como tal; aclaración del avance actual.
p=doc.add_paragraph('Actualización de fase 3 al 19 de noviembre de 2026. Integramos detector experimental, prealerta cancelable y enlace BLE. El ensayo físico utiliza umbrales reducidos; no validamos accidentes reales.');p.runs[0].font.size=Pt(12)
next(q for q in doc.paragraphs if q.text.startswith('En este avance verificamos la cadena'))._p.addnext(p._p)
doc.core_properties.author='Equipo SIDAM';doc.core_properties.title='SIDAM Informe de avance Fases 2 y 3'
doc.save(OUT/'SIDAM_Informe_Fases_2_y_3.docx')
print('Bloques',len(blocks),'palabras',sum(len(x['text'].split()) for x in blocks),'intervalos',dict(counts))
