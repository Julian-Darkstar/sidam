from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
D=Document()
s=D.sections[0];s.page_width=Inches(8.27);s.page_height=Inches(11.69)
s.top_margin=Inches(.72);s.bottom_margin=Inches(.72);s.left_margin=Inches(.8);s.right_margin=Inches(.8)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Caption']:
 st=D.styles[name];st.font.name='Calibri';st.font.color.rgb=RGBColor(0,0,0)
D.styles['Normal'].font.size=Pt(11)
D.styles['Normal'].paragraph_format.line_spacing=1.08
D.styles['Normal'].paragraph_format.space_after=Pt(7)
D.styles['Title'].font.size=Pt(25)
D.styles['Heading 1'].font.size=Pt(18);D.styles['Heading 1'].paragraph_format.space_after=Pt(10)
D.styles['Heading 2'].font.size=Pt(13);D.styles['Heading 2'].paragraph_format.space_before=Pt(10)
D.styles['Caption'].font.size=Pt(9);D.styles['Caption'].font.italic=True
D.core_properties.author='Equipo SIDAM';D.core_properties.title='Conexión Bluetooth entre ESP32 C3 y Android'
footer=s.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run('SIDAM  |  ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
for r in footer.runs:r.font.size=Pt(9)

def p(t,style=None):return D.add_paragraph(t,style)
def h(t):D.add_heading(t,1)
def sub(t):D.add_heading(t,2)
def page(t):D.add_page_break();h(t)
def bullets(items):
 for t in items:p(t,'List Bullet')
def code(t):
 q=D.add_paragraph();q.paragraph_format.space_before=Pt(4);q.paragraph_format.space_after=Pt(9)
 q.paragraph_format.line_spacing=1
 q.paragraph_format.keep_together=True
 pr=q._p.get_or_add_pPr();sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'F2F4F5');pr.append(sh)
 r=q.add_run(t.strip());r.font.name='DejaVu Sans Mono';r.font.size=Pt(8)
 return q

def table(headers,rows,widths=None):
 t=D.add_table(rows=1,cols=len(headers));t.style='Light Shading Accent 1'
 for i,x in enumerate(headers):t.rows[0].cells[i].text=x
 for row in rows:
  for c,x in zip(t.add_row().cells,row):c.text=str(x)
 for row in t.rows:
  trPr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trPr.append(cant)
  for cell in row.cells:
   for q in cell.paragraphs:
    q.paragraph_format.space_after=Pt(4);q.paragraph_format.space_before=Pt(3)
    for r in q.runs:r.font.size=Pt(9.5);r.font.color.rgb=RGBColor(0,0,0)
 for c in t.rows[0].cells:
  for r in c.paragraphs[0].runs:r.bold=True
 hdr=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(hdr)
 return t

def img(path,width=None,height=None):
 q=D.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER
 q.paragraph_format.keep_with_next=True
 q.add_run().add_picture(str(ROOT/path),width=Inches(width) if width else None,height=Inches(height) if height else None)

def pair(paths,height,captions):
 t=D.add_table(rows=1,cols=2)
 for cell,path,caption in zip(t.rows[0].cells,paths,captions):
  q=cell.paragraphs[0];q.alignment=WD_ALIGN_PARAGRAPH.CENTER
  q.add_run().add_picture(str(ROOT/path),height=Inches(height))
  q=cell.add_paragraph(caption,'Caption');q.alignment=WD_ALIGN_PARAGRAPH.CENTER

# 1
p('Tecnológico Nacional de México en Celaya').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Lenguajes de Interfaz').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Conexión Bluetooth entre ESP32 C3 y Android','Title').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Práctica de envío y recepción de información con un celular','Subtitle').alignment=WD_ALIGN_PARAGRAPH.CENTER
img('assets/identidad/sidam_logo_aprobado.png',width=2.7)
p('Equipo SIDAM').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Godínez Ramírez Nicolás\nJiménez Cortés Julián Moisés\nLeón Hurtado Arturo\nLópez Gómez Ismael\nRivera Torres Juan Ángel').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Docente Carlos Gerardo Euresty Uribe\nPruebas realizadas el 16 y 19 de noviembre de 2026\nDocumento elaborado el 19 de noviembre de 2026').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('En esta práctica establecimos una comunicación Bluetooth de bajo consumo entre la ESP32-C3 y un teléfono Android. Enviamos comandos desde el celular, recibimos respuestas y notificaciones, y activamos un aviso sonoro con nuestra aplicación. La práctica presenta el procedimiento, el código empleado y las evidencias obtenidas.')

# 2
page('1 Objetivo y fundamentos de la comunicación')
p('Nuestro objetivo fue intercambiar información en ambos sentidos entre la ESP32-C3 y el celular, primero con una herramienta de diagnóstico y después con una aplicación propia. Comprobamos la lectura de un mensaje, el envío de un comando y la recepción de eventos de prueba.')
sub('Qué significa Bluetooth de bajo consumo')
p('Bluetooth Low Energy, abreviado BLE, permite comunicar dispositivos cercanos mediante paquetes pequeños. La ESP32-C3 admite BLE; en esta práctica no transmitimos audio desde la placa. Enviamos texto y el teléfono reproduce un archivo de sonido guardado en la app (Espressif Systems, s. f.; Android Developers, s. f.-a).')
table(['Concepto','Aplicación en nuestra práctica'],[
('Periférico y servidor','La ESP32-C3 anuncia su presencia como SIDAM-F3 y ofrece datos y comandos.'),
('Central y cliente','El celular busca la placa, establece la conexión y utiliza sus servicios.'),
('Servicio','Agrupa las funciones de comunicación de SIDAM.'),
('Característica','Dato o punto de intercambio dentro del servicio; puede permitir lectura, escritura o notificación.'),
('UUID','Identificador único que permite localizar el servicio y sus características, aunque aparezcan como Unknown en nRF Connect.'),
('Notificación','Aviso que la placa envía a un cliente suscrito, sin una nueva solicitud de lectura.')])
sub('Cómo circula la información')
p('Celular escribe TEST → ESP32-C3 valida el comando → espera aproximadamente un segundo → envía TEST_EVENT:n → celular recibe el aviso y muestra el evento. Nuestra app también inicia un sonido de cuatro segundos.')
p('Utilizamos GATT, el esquema que organiza los servicios y características de BLE. Una lectura solicita un valor; una escritura envía un dato; la suscripción habilita los avisos posteriores. Estas operaciones cumplen funciones diferentes y no se sustituyen entre sí.')

# 3
page('2 Materiales y montaje utilizado')
table(['Elemento','Uso'],[
('ESP32-C3 SuperMini','Ejecuta el programa del sensor y el servicio BLE.'),
('Módulo inercial y protoboard','Montaje que ya utilizábamos para obtener aceleración y giro. El módulo está rotulado MPU6050, pero su identificación electrónica corresponde a MPU6500.'),
('Cable USB y computadora','Alimentación, compilación, carga y lectura del puerto serial.'),
('Xiaomi 12 Lite con Android 14','Búsqueda, conexión, envío de comandos y recepción de eventos.'),
('nRF Connect for Mobile','Cliente BLE de diagnóstico de Nordic Semiconductor.'),
('App SIDAM versión 0.1','Cliente propio de pruebas, con avisos visuales y audio multimedia.')])
p('Mantuvimos el cableado de la adquisición: 3V3 a VCC, GND a GND, GPIO4 a SDA, GPIO5 a SCL y AD0 a tierra. SDA transporta datos y SCL proporciona la señal de reloj del enlace I2C entre placa y sensor. Bluetooth no necesita cables entre la placa y el teléfono.')
p('No conectamos botón ni zumbador para esta práctica. El sensor no es necesario para intercambiar los mensajes TEST, pero lo conservamos para verificar que la comunicación añadida no impidiera recibir sus lecturas.')
pair(['informe/fotos_circuito/esp32_conexiones.png','informe/fotos_circuito/imu_conexiones.png'],2.7,['Figura 1a. Placa y conexiones del montaje previo.','Figura 1b. Módulo inercial del mismo montaje.'])
p('Fuente de las figuras 1a y 1b: fotografías propias del montaje de octubre de 2026, reutilizado en las pruebas de noviembre. No corresponden a una nueva sesión fotográfica.')
p('Trabajamos con ESP-IDF v6.1-beta1, C y la biblioteca NimBLE para el firmware. Para Android utilizamos Java, Android Views y componentes Material, con JDK 17, Gradle 8.11.1 y Android Gradle Plugin 8.9.2. El equipo de pruebas y las versiones se registraron en la bitácora.')

# 4
page('3 Protocolo de intercambio de mensajes')
p('Definimos un servicio propio para distinguir los datos de SIDAM de los servicios generales de Bluetooth. Los identificadores se mantienen iguales en el firmware y en la app. En nRF Connect pueden aparecer como Unknown Service o Unknown Characteristic; esto no significa que exista un error.')
table(['Elemento','UUID'],[
('Servicio SIDAM','7a1d0001-8e10-4b7c-a321-19d8c0f2b601'),
('Estado y notificaciones','7a1d0002-8e10-4b7c-a321-19d8c0f2b601'),
('Comandos','7a1d0003-8e10-4b7c-a321-19d8c0f2b601')])
table(['Operación','Dato y significado'],[
('Leer estado','LINK_READY significa que el servicio responde. No afirma que el sistema detecte accidentes.'),
('Escribir comando','TEST, cuatro bytes ASCII: 54 45 53 54 en hexadecimal. Se escribe con respuesta.'),
('Recibir notificación','TEST_EVENT:n identifica una emisión de prueba. El contador cambia entre eventos y se reinicia con el programa.'),
('Suscribirse','El descriptor 0x2902 habilita las notificaciones para la conexión actual.')])
p('Una lectura manual sigue devolviendo LINK_READY aunque antes hayamos recibido un evento. Los eventos llegan por la ruta de notificaciones. La confirmación de escritura solo indica aceptación del comando; no demuestra que el teléfono haya recibido la notificación posterior.')
code('''{.uuid = &status_uuid.u, .access_cb = read_status,
 .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_NOTIFY,
 .val_handle = &status_handle},
{.uuid = &command_uuid.u, .access_cb = write_command,
 .flags = BLE_GATT_CHR_F_WRITE}''')
p('Fragmento de firmware/main/sidam_ble.c. READ permite consultar el estado, NOTIFY permite recibir avisos y WRITE habilita el envío de comandos desde el teléfono. status_handle es el identificador interno del dato que notificamos.')

# 5
page('4 Inicialización y anuncio de la ESP32 C3')
p('Primero inicializamos la memoria de configuración y NimBLE. Registramos los servicios y dejamos que la biblioteca ejecute la comunicación en su propia tarea. El anuncio comienza después de que la biblioteca sincroniza su estado interno; así no intentamos transmitir antes de que Bluetooth esté preparado.')
code('''esp_err_t err = nvs_flash_init();
if (err != ESP_OK) return err;
err = nimble_port_init();
if (err != ESP_OK) return err;
ble_hs_cfg.sync_cb = on_sync;
ble_svc_gap_init();
ble_svc_gatt_init();
if (ble_svc_gap_device_name_set("SIDAM-F3") ||
    ble_gatts_count_cfg(services) || ble_gatts_add_svcs(services))
    return ESP_FAIL;
nimble_port_freertos_init(host_task);''')
p('Fragmento de sidam_ble_start en firmware/main/sidam_ble.c. NVS es la memoria no volátil usada por la plataforma; GAP gestiona aspectos como el nombre y la conexión; GATT organiza nuestros datos. En la función completa también inicializamos el temporizador de eventos de prueba.')
code('''fields.flags = BLE_HS_ADV_F_DISC_GEN |
               BLE_HS_ADV_F_BREDR_UNSUP;
fields.uuids128 = &service_uuid;
fields.num_uuids128 = 1;
fields.uuids128_is_complete = 1;
int rc = ble_gap_adv_set_fields(&fields);

response.name = (uint8_t *)"SIDAM-F3";
response.name_len = strlen("SIDAM-F3");
response.name_is_complete = 1;
rc = ble_gap_adv_rsp_set_fields(&response);''')
p('Fragmentos de advertise. Anunciamos el UUID del servicio y colocamos el nombre en la respuesta al escaneo. La bandera BREDR_UNSUP indica que el anuncio corresponde a BLE, sin Bluetooth clásico. La función completa comprueba los resultados y llama a ble_gap_adv_start para permitir conexiones (Espressif Systems, s. f.).')
p('En la prueba limitamos la placa a una conexión simultánea. Por eso desconectamos nRF Connect antes de usar nuestra app. Al perder la conexión, el firmware cancela el envío pendiente y vuelve a anunciar SIDAM-F3. No establecemos un vínculo persistente de emparejamiento: las capturas muestran NOT BONDED.')

# 6
page('5 Recepción del comando y envío de la notificación')
p('La placa recibe el comando por la característica de escritura. Comprobamos longitud, contenido, conexión y suscripción antes de programar el evento. TEST es sensible a mayúsculas y no debe contener espacios ni salto de línea.')
code('''char command[4];
if (OS_MBUF_PKTLEN(ctxt->om) != sizeof(command))
    return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
if (ble_hs_mbuf_to_flat(ctxt->om, command, sizeof(command), NULL))
    return BLE_ATT_ERR_UNLIKELY;
if (memcmp(command, "TEST", sizeof(command)))
    return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
if (!subscribed || connection != active_connection || test_pending)
    return BLE_ATT_ERR_UNLIKELY;''')
p('Fragmento de write_command. El paquete BLE se recibe en un búfer; lo copiamos a cuatro bytes y lo comparamos con TEST. Rechazamos un nuevo comando si hay otro evento pendiente. Después convertimos 1000 ms a unidades del temporizador y programamos la función de envío sin bloquear el ciclo de adquisición.')
code('''test_pending = true;
ble_npl_time_t delay;
if (ble_npl_time_ms_to_ticks(1000, &delay) ||
    ble_npl_callout_reset(&test_callout, delay)) {
    test_pending = false;
    return BLE_ATT_ERR_INSUFFICIENT_RES;
}''')
code('''char value[20];
unsigned sequence = (++test_sequence) % 1000000;
snprintf(value, sizeof(value), "TEST_EVENT:%u", sequence);
struct os_mbuf *message =
    ble_hs_mbuf_from_flat(value, strlen(value));
if (!message) {
    ESP_LOGE(TAG, "Sin memoria para evento de prueba");
    return;
}
int rc = ble_gatts_notify_custom(active_connection,
                                status_handle, message);''')
p('Fragmento de send_test_event. Construimos el mensaje con un contador y lo enviamos al cliente suscrito. Cabe en los 20 bytes útiles del tamaño mínimo habitual de intercambio. rc igual a cero indica que la biblioteca aceptó el envío; para acreditar recepción necesitamos observar el mensaje en el teléfono. Los saltos de línea de estos extractos se ajustaron para su lectura; el archivo completo conserva los controles adicionales.')

# 7
page('6 Conexión y suscripción desde Android')
p('La aplicación solicita los permisos de dispositivos cercanos para buscar y conectar con BLE en Android 14. Filtramos por el UUID del servicio, mostramos las placas encontradas y dejamos elegir una. Después de conectar descubrimos el servicio y habilitamos las notificaciones (Android Developers, s. f.-a y s. f.-b).')
code('''<uses-permission
    android:name="android.permission.BLUETOOTH_SCAN"
    android:usesPermissionFlags="neverForLocation" />
<uses-permission
    android:name="android.permission.BLUETOOTH_CONNECT" />''')
p('Fragmento del manifiesto Android. La app también declara permisos limitados a versiones antiguas para mantener compatibilidad. No solicitamos acceso a contactos, llamadas ni Internet en esta versión.')
code('''g.setCharacteristicNotification(state, true);
g.writeDescriptor(descriptor,
    BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE);''')
p('Operaciones de suscripción en MainActivity.java para Android 14. Activamos el manejo local de avisos y escribimos el descriptor de configuración de la placa. La función completa comprueba errores. Solo al recibir una escritura de descriptor correcta mostramos Conectado y avisos activados y habilitamos la solicitud de TEST.')
code('''byte[] bytes = "TEST".getBytes(StandardCharsets.US_ASCII);
queued = gatt.writeCharacteristic(command, bytes,
    BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT)
    == BluetoothStatusCodes.SUCCESS;''')
p('Fragmento de requestTest para Android 14. WRITE_TYPE_DEFAULT solicita una escritura con respuesta. queued indica que Android aceptó iniciar la operación; el resultado remoto llega en onCharacteristicWrite. La recepción del evento posterior se procesa por otra función.')
p('La búsqueda dura hasta 12 s y la preparación de conexión hasta 15 s. Si falla, mostramos el motivo y permitimos volver a intentar. No iniciamos una reconexión automática. Al salir de la pantalla cerramos la conexión y detenemos el sonido; por tanto, esta app es un banco de pruebas en primer plano.')

# 8
page('7 Recepción del evento y reproducción del sonido')
p('Android entrega las notificaciones mediante una función de retorno o callback. En ella enviamos el trabajo al hilo principal, que es el encargado de actualizar la pantalla. Comprobamos que el mensaje pertenezca a la conexión vigente y que tenga el formato esperado.')
code('''@Override public void onCharacteristicChanged(
        BluetoothGatt g, BluetoothGattCharacteristic c, byte[] value) {
    if (STATUS.equals(c.getUuid()))
        main.post(() -> receive(g, value));
}''')
code('''public static String parse(byte[] value) {
    String text = new String(value, StandardCharsets.US_ASCII);
    return text.matches("TEST_EVENT:[0-9]{1,6}") ? text : null;
}''')
p('Fragmentos de MainActivity.java y EventProtocol.java. Solo reconocemos TEST_EVENT seguido de uno a seis dígitos. En receive descartamos mensajes no reconocidos y duplicados; para un evento válido actualizamos el texto y llamamos a playSound. No interpretamos LINK_READY como una alarma.')
code('''AudioAttributes attr = new AudioAttributes.Builder()
    .setUsage(AudioAttributes.USAGE_MEDIA)
    .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
    .build();
player = MediaPlayer.create(this, mx.edu.sidam.R.raw.aviso, attr, 0);
player.setOnCompletionListener(p -> stopSound());
player.start();''')
p('Fragmentos de playSound. El archivo aviso.wav dura cuatro segundos. Solicitamos temporalmente el uso de audio a Android y permitimos detenerlo con un botón; la función completa maneja fallos y libera el reproductor. USAGE_MEDIA utiliza el volumen multimedia y la salida seleccionada por el sistema, no una llamada telefónica (Android Developers, s. f.-c).')
p('Probar sonido del teléfono ejecuta únicamente una prueba local. Solicitar evento de prueba recorre la comunicación celular → placa → celular antes del audio. Detener sonido solo silencia el reproductor: todavía no envía una cancelación a la placa. No identificamos una salida específica al intercomunicador porque aún no contamos con esa comprobación.')

# 9
page('8 Procedimiento realizado')
sub('Preparación y lectura inicial')
p('Conectamos por USB el montaje que ya funcionaba. Confirmamos que seguía enviando filas del sensor y añadimos el servicio BLE sin cambiar los rangos de adquisición. Compilamos y cargamos el firmware; la herramienta verificó los datos escritos. En el teléfono activamos Bluetooth y abrimos nRF Connect.')
p('Buscamos SIDAM-F3, conectamos y abrimos el servicio 7a1d0001. En la característica 7a1d0002 pulsamos la lectura. Recibimos LINK_READY, que comprobó el acceso al dato del servicio. La figura 2 conserva esa lectura inicial.')
sub('Escritura y notificaciones con nRF Connect')
p('Después cargamos la versión fase-3-notify-02. Desconectamos la sesión anterior, actualizamos los servicios y habilitamos NOTIFY en 7a1d0002. El descriptor mostró Notifications enabled. En 7a1d0003 escribimos TEST en formato Text o UTF-8, sin espacios. Esperamos el mensaje sin pulsar la lectura manual y repetimos el ensayo. Conservamos TEST_EVENT:2 y TEST_EVENT:3 en las figuras 3a y 3b.')
sub('Aplicación propia en el Xiaomi')
p('Instalamos el APK de depuración SIDAM versión 0.1. Desconectamos nRF Connect, abrimos la app, concedimos permisos y buscamos la placa. Esperamos la confirmación de suscripción y utilizamos Solicitar evento de prueba. La app mostró el mensaje y activó la reproducción. También probamos el sonido local, identificado por separado en el registro.')
p('El video muestra una nueva conexión y suscripción a las 14:09:26, una prueba local de sonido a las 14:09:31 y la solicitud de TEST a las 14:09:35. A las 14:09:36 se registran TEST_EVENT:4 y el inicio del audio. Confirmamos el funcionamiento sonoro durante el ensayo. Las figuras 4a y 4b son fotogramas de ese video.')
sub('Evidencias y reproducción')
p('Conservamos el código del firmware en firmware/main/sidam_ble.c y la app en android/app/src/main/java/mx/edu/sidam/. Las capturas y el video se encuentran en evidencias/fase3/ y evidencias/fase3/android/. El procedimiento detallado se conserva también en docs/07_prueba_notificaciones_ble.md y android/README.md.')
p('Para repetir la práctica se necesita el firmware con notificaciones y solo un cliente conectado a la vez. Si el teléfono conserva una lista antigua de servicios, es necesario desconectar y actualizarla antes de buscar la característica de escritura.')

# 10
page('9 Evidencia de lectura y notificaciones')
p('Conectamos el cliente nRF Connect con SIDAM-F3 y leímos LINK_READY en el servicio propio. La captura muestra CONNECTED y NOT BONDED: hubo conexión sin guardar un vínculo persistente de emparejamiento.')
img('evidencias/fase3/android_ble_lectura_20261119.png',height=6.65)
p('Figura 2. Lectura de LINK_READY desde nRF Connect en el Xiaomi. El valor hexadecimal representa el mismo texto. Fuente: captura propia del 19 de noviembre de 2026.','Caption')

# 11
page('10 Evidencia de recepción de dos eventos')
p('Después de activar las notificaciones y escribir TEST, recibimos dos mensajes diferentes. El descriptor Notifications enabled confirma la suscripción; el campo WRITE conserva el comando enviado. Estas capturas acreditan recepción, no una detección física de accidente.')
pair(['evidencias/fase3/android_notify_evento_2_20261119.png','evidencias/fase3/android_notify_evento_3_20261119.png'],6.45,['Figura 3a. Recepción de TEST_EVENT:2.','Figura 3b. Recepción de TEST_EVENT:3.'])
p('Fuente: capturas propias del Xiaomi, 19 de noviembre de 2026. Los números son identificadores de los eventos de prueba; que la primera captura muestre 2 no demuestra que se haya perdido el evento 1.','Caption')

# 12
page('11 Evidencia de la aplicación propia')
p('El video registra la app instalada en el Xiaomi. Distinguimos la reproducción local de sonido del aviso que sigue a un evento recibido. El sistema aplica la tipografía y el modo oscuro configurados en el teléfono.')
pair(['evidencias/fase3/android/video_10s_audio_local.png','evidencias/fase3/android/video_17s_evento_4.png'],6.35,['Figura 4a. Prueba local de sonido y conexión registrada.','Figura 4b. Recepción de TEST_EVENT:4 e inicio de audio.'])
p('Fuente: fotogramas a los 10 y 17 s del video propio prueba_xiaomi_20261119.mp4, de 19.365 s. La confirmación de sonido audible corresponde al ensayo reportado por el equipo. El registro no identifica por sí solo si el audio salió del altavoz o de un accesorio.','Caption')

# 13
page('12 Resultados y revisión de la práctica')
table(['Comprobación','Resultado y evidencia'],[
('Conexión y lectura','SIDAM-F3 conectado y LINK_READY leído en nRF Connect. Figura 2.'),
('Envío celular a placa','Escritura de TEST en la característica de comandos. Figuras 3a y 3b; registro de la app.'),
('Envío placa a celular','Recepción de TEST_EVENT:2 y :3 con suscripción habilitada. Figuras 3a y 3b.'),
('Cliente Android propio','Registro de suscripción y recepción de TEST_EVENT:4. Figura 4b y video.'),
('Audio','Reproducción local y ruta de audio tras recibir el evento; funcionamiento sonoro confirmado durante el ensayo.'),
('Adquisición conservada','Tras cargar las notificaciones recibimos 249 muestras válidas en una observación de 5 s; mediana de intervalo 20 ms y máximo 40 ms.'),
('Validación de mensajes','11 casos de formato válidos e inválidos correctos en la prueba de EventProtocol.'),
('Compilación y revisión Android','APK generado; revisión estática sin errores, con 26 avisos no bloqueantes conservados en el informe de Lint.')])
p('Los 249 registros proceden de notify_02_resumen.json y del archivo serial asociado. Ese intervalo corto no demuestra estabilidad prolongada ni ausencia absoluta de pérdidas. Tampoco mide el desempeño de radio durante todas las acciones del teléfono.')
sub('Interpretación')
p('Comprobamos intercambio en ambos sentidos: el celular ordena una prueba y la placa devuelve un mensaje. Pasar de nRF Connect a nuestra app permitió utilizar el mismo servicio para actualizar la interfaz y ejecutar audio local. La recepción de un aviso diferente en cada ensayo muestra que no dependemos únicamente de una lectura manual del mismo valor.')
p('Los tiempos del video se muestran con resolución de segundos. La solicitud a las 14:09:35 y la recepción a las 14:09:36 son compatibles con la espera programada, pero no permiten afirmar una latencia exacta de un segundo. La secuencia visible de reconexión acredita ese ensayo particular, no recuperación automática ni estabilidad prolongada.')

# 14
page('13 Limitaciones y conclusiones')
p('Con esta práctica demostramos conexión BLE, lectura, escritura y recepción de notificaciones con la ESP32-C3 y un celular Android. Nuestra app reconoció el evento de prueba y ejecutó un aviso sonoro. La evidencia física complementó la compilación: un programa que compila no prueba por sí solo que el teléfono reciba los datos.')
p('El uso permanece limitado al primer plano. No validamos pantalla bloqueada, ejecución en segundo plano, alcance de 10 m ni estabilidad prolongada. No medimos la ruta de salida al intercomunicador ni confirmamos con el video si el sonido terminó por pulsación manual o por agotarse los cuatro segundos. La conexión de laboratorio no incluye emparejamiento autenticado ni confirmación de recepción a nivel de aplicación.')
p('TEST_EVENT es un aviso artificial solicitado por comando. Todavía no representa un accidente, una cuenta regresiva ni una llamada. La práctica proporciona una base de comunicación para integrar esas funciones y probarlas de manera independiente. El logo de la portada fue aprobado después del ensayo; el APK 0.1 del video aún conserva su icono inicial.')
sub('Referencias bibliográficas')
refs=[
'Android Developers. (s. f.-a). Connect to a GATT server. https://developer.android.com/develop/connectivity/bluetooth/ble/connect-gatt-server',
'Android Developers. (s. f.-b). Bluetooth permissions. https://developer.android.com/develop/connectivity/bluetooth/bt-permissions',
'Android Developers. (s. f.-c). Manage audio focus. https://developer.android.com/media/optimize/audio-focus',
'Espressif Systems. (s. f.). Bluetooth LE overview for ESP32-C3. ESP-IDF Programming Guide. https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/ble/overview.html',
'Nordic Semiconductor. (s. f.). nRF Connect for Mobile. https://www.nordicsemi.com/Products/Development-tools/nRF-Connect-for-mobile',
'Equipo SIDAM. (2026). Código y evidencias de la práctica Bluetooth [Archivos del proyecto, rama fase-3]. Firmware, aplicación Android, capturas y video conservados en la carpeta sidam. Base pública del proyecto: https://github.com/Julian-Darkstar/sidam. La publicación de los cambios de fase 3 se verifica por separado del registro local.'
]
for ref in refs:
 q=p(ref);q.paragraph_format.left_indent=Inches(.2);q.paragraph_format.first_line_indent=Inches(-.2)
 for r in q.runs:r.font.size=Pt(9)
p('Archivos de evidencia: android_ble_lectura_20261119.png; android_notify_evento_2_20261119.png; android_notify_evento_3_20261119.png; android/prueba_xiaomi_20261119.mp4; android/video_10s_audio_local.png; android/video_17s_evento_4.png. Todos dentro de evidencias/fase3/.')
# Eliminar bordes heredados del título de la plantilla base.
for st in [D.styles['Title'], D.styles['Subtitle']]:
 for border in st.element.xpath('.//w:pBdr'):
  border.getparent().remove(border)
for para in D.paragraphs:
 if para.style.name in ['Title', 'Subtitle']:
  for border in para._p.xpath('.//w:pBdr'):
   border.getparent().remove(border)
D.save(OUT/'Practica_Bluetooth_ESP32_Android.docx')
print(OUT/'Practica_Bluetooth_ESP32_Android.docx')
