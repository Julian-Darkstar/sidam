package mx.edu.sidam;

import android.Manifest;
import android.app.*;
import android.bluetooth.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.media.*;
import android.os.*;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;

/**
 * Servicio en primer plano (tipo connectedDevice): mantiene la conexion con el casco SIDAM
 * emparejado desde los ajustes de Bluetooth, recibe el estado y muestra la prealerta como
 * notificacion aunque la app este cerrada. Es el unico duenio de la conexion GATT.
 */
public class SidamService extends Service {
    public static final UUID SERVICE = UUID.fromString("7a1d0001-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID STATUS = UUID.fromString("7a1d0002-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID COMMAND = UUID.fromString("7a1d0003-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID DETECTOR = UUID.fromString("7a1d0004-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID OTA_CONTROL = UUID.fromString("7a1d0005-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID OTA_DATA = UUID.fromString("7a1d0006-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID VERSION = UUID.fromString("7a1d0007-8e10-4b7c-a321-19d8c0f2b601");
    static final UUID CCCD = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    static final String ACTION_START = "mx.edu.sidam.START", ACTION_COMMAND = "mx.edu.sidam.COMMAND",
        ACTION_STOP = "mx.edu.sidam.STOP", EXTRA_COMMAND = "command";
    static final String CH_STATUS = "sidam_estado", CH_ALERT = "sidam_alerta_v2";
    static final int NOTIF_STATUS = 1, NOTIF_ALERT = 2;

    /** Estado de la conexion visto por la interfaz. */
    public enum Link { NO_PERMISSION, BLUETOOTH_OFF, NOT_PAIRED, CONNECTING, READY, KEY_ERROR }

    public interface Listener { void onSidamChanged(); }
    public final class LocalBinder extends Binder { SidamService service() { return SidamService.this; } }

    private final IBinder binder = new LocalBinder();
    private final Handler main = new Handler(Looper.getMainLooper());
    private final List<Listener> listeners = new ArrayList<>();
    private final ArrayDeque<Runnable> queue = new ArrayDeque<>();
    private final Set<String> events = new HashSet<>();
    private final StringBuilder history = new StringBuilder();
    private BluetoothAdapter adapter;
    private BluetoothGatt gatt;
    private BluetoothDevice device;
    private BluetoothGattCharacteristic command, status, detector, otaControl, otaData, versionChr;
    private boolean cacheRefreshed;
    // Actualizacion por Bluetooth (OTA)
    private byte[] otaImage;
    private int otaSent, otaChunk = 20, otaWrites;
    private String otaTarget = "";
    boolean otaRunning;
    String firmwareVersion = "", otaStatus = "";
    private boolean busy, stopping;
    private int opEpoch, stateEpoch, retry;
    private String soundingKey = "";
    private MediaPlayer player;
    private AudioManager audio;
    private AudioFocusRequest focus;
    private Vibrator vibrator;
    // Voz de la prealerta (texto a voz del sistema, por el canal de alarma). Si no hay voz en espanol se usa el pitido.
    static final String VOICE_PRE = "Parece que has tenido un accidente. Si es una falsa alarma, presiona el botón del casco para desactivar la alerta.";
    static final String VOICE_ALERT = "No hubo respuesta. La alerta está activa.";
    static final String VOICE_ALERT_BYSTANDER = "Posible accidente. La persona de este casco no responde. Si la encuentras, llama al nueve uno uno.";
    static final String VOICE_ALERT_CONTACT = "No hubo respuesta. Enviando tu ubicación y llamando a tu contacto de confianza.";
    Emergency emergency;
    static final String VOICE_CANCEL = "Alerta desactivada.";
    private TextToSpeech tts;
    private boolean ttsReady;
    private int voiceEpoch;
    private String voiceText;
    private boolean voiceRepeat;

    // Estado publico (solo se modifica en el hilo principal)
    Link link = Link.CONNECTING;
    String deviceName = "", detectorStatus = "", lastEvent = "", lastPattern = "", health = "";
    PrealertState state;
    long lastEventTime;

    public static void start(Context c) {
        Intent i = new Intent(c, SidamService.class).setAction(ACTION_START);
        try { c.startForegroundService(i); } catch (RuntimeException ignored) { }
    }
    static Intent commandIntent(Context c, String cmd) {
        return new Intent(c, SidamService.class).setAction(ACTION_COMMAND).putExtra(EXTRA_COMMAND, cmd);
    }

    @Override public void onCreate() {
        super.onCreate();
        BluetoothManager m = getSystemService(BluetoothManager.class);
        adapter = m == null ? null : m.getAdapter();
        audio = getSystemService(AudioManager.class);
        vibrator = getSystemService(Vibrator.class);
        initVoice();
        emergency = new Emergency(this);
        createChannels();
        IntentFilter f = new IntentFilter();
        f.addAction(BluetoothAdapter.ACTION_STATE_CHANGED);
        f.addAction(BluetoothDevice.ACTION_BOND_STATE_CHANGED);
        f.addAction(BluetoothDevice.ACTION_ACL_CONNECTED);
        registerReceiver(btReceiver, f);
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        goForeground();
        String action = intent == null ? ACTION_START : intent.getAction();
        if (ACTION_STOP.equals(action)) { stopping = true; disconnect(); stopForeground(STOP_FOREGROUND_REMOVE); stopSelf(); return START_NOT_STICKY; }
        if (ACTION_COMMAND.equals(action)) {
            String cmd = intent.getStringExtra(EXTRA_COMMAND);
            if (cmd != null) send(cmd);
        }
        stopping = false;
        if (gatt == null) connectBonded();
        return START_STICKY;
    }

    @Override public IBinder onBind(Intent intent) { return binder; }
    @Override public void onDestroy() {
        stopping = true; unregisterReceiver(btReceiver); disconnect(); stopSound(); if (tts != null) tts.shutdown(); super.onDestroy();
    }

    // ---------- Interfaz con la Activity ----------
    void addListener(Listener l) { listeners.add(l); l.onSidamChanged(); }
    void removeListener(Listener l) { listeners.remove(l); }
    String history() { return history.toString(); }
    boolean ready() { return link == Link.READY; }
    private void changed() { for (Listener l : new ArrayList<>(listeners)) l.onSidamChanged(); updateStatusNotification(); }
    void record(String message) {
        String t = new SimpleDateFormat("HH:mm:ss", Locale.ROOT).format(new Date());
        history.insert(0, t + " · " + message + "\n");
        android.util.Log.i("SIDAM", message); // para calibrar desde la laptop (adb logcat -s SIDAM)
        persist(message);
        if (history.length() > 6000) history.setLength(6000);
    }

    /** Registro de pruebas en archivo (uno por dia): sobrevive a recorridos largos, a diferencia de logcat.
     *  Ruta: Android/data/mx.edu.sidam/files/registros/sidam-AAAA-MM-DD.txt */
    void persist(String message) {
        try {
            java.io.File dir = new java.io.File(getExternalFilesDir(null), "registros");
            if (!dir.isDirectory() && !dir.mkdirs()) return;
            Date now = new Date();
            java.io.File f = new java.io.File(dir, "sidam-" + new SimpleDateFormat("yyyy-MM-dd", Locale.ROOT).format(now) + ".txt");
            try (java.io.FileWriter w = new java.io.FileWriter(f, true)) {
                w.write(new SimpleDateFormat("HH:mm:ss.SSS", Locale.ROOT).format(now) + " " + message + "\n");
            }
        } catch (java.io.IOException | RuntimeException ignored) { }
    }

    // ---------- Conexion con el dispositivo emparejado ----------
    private boolean permitted() {
        return Build.VERSION.SDK_INT < 31 || checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED;
    }
    /** El casco se empareja en Ajustes > Bluetooth; aqui solo se busca entre los emparejados. */
    private BluetoothDevice findBonded() {
        try {
            for (BluetoothDevice d : adapter.getBondedDevices()) {
                String n = d.getName();
                if (n != null && n.startsWith("SIDAM")) return d;
            }
        } catch (SecurityException ignored) { }
        return null;
    }
    private void connectBonded() {
        main.removeCallbacks(retryConnect);
        if (adapter == null) { setLink(Link.BLUETOOTH_OFF); return; }
        if (!permitted()) { setLink(Link.NO_PERMISSION); return; }
        if (!adapter.isEnabled()) { setLink(Link.BLUETOOTH_OFF); return; }
        BluetoothDevice d = findBonded();
        if (d == null) { setLink(Link.NOT_PAIRED); return; }
        device = d;
        try { deviceName = d.getName(); } catch (SecurityException e) { deviceName = "SIDAM"; }
        if (link != Link.KEY_ERROR) setLink(Link.CONNECTING); // el aviso de llave queda visible hasta reconectar
        try {
            // autoConnect=true: Android reconecta solo cuando el casco vuelve a estar en alcance.
            gatt = d.connectGatt(this, true, callback, BluetoothDevice.TRANSPORT_LE);
            record("Esperando al casco " + deviceName);
        } catch (SecurityException e) { setLink(Link.NO_PERMISSION); }
    }
    private final Runnable retryConnect = () -> { if (!stopping && gatt == null) connectBonded(); };
    private void disconnect() {
        BluetoothGatt old = gatt; gatt = null;
        command = status = detector = otaControl = otaData = versionChr = null; queue.clear(); busy = false; opEpoch++;
        if (old != null) { try { old.disconnect(); } catch (SecurityException ignored) { } try { old.close(); } catch (SecurityException ignored) { } }
    }
    private void lost(String reason, boolean keyError) {
        if (otaRunning) { otaRunning = false; otaImage = null; otaStatus = "Actualización interrumpida: se perdió la conexión. El casco sigue con su firmware anterior."; }
        disconnect();
        detectorStatus = ""; state = null; stateEpoch++; soundingKey = "";
        stopSound(); cancelAlertNotification();
        record(reason);
        setLink(keyError ? Link.KEY_ERROR : Link.CONNECTING);
        if (!stopping) main.postDelayed(retryConnect, Math.min(30000, 1500L << Math.min(retry++, 4)));
    }
    private void setLink(Link l) { if (link != l) { link = l; changed(); } else updateStatusNotification(); }

    private final BroadcastReceiver btReceiver = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) {
            String a = i.getAction();
            if (BluetoothAdapter.ACTION_STATE_CHANGED.equals(a)) {
                int s = i.getIntExtra(BluetoothAdapter.EXTRA_STATE, -1);
                if (s == BluetoothAdapter.STATE_ON) { retry = 0; connectBonded(); }
                else if (s == BluetoothAdapter.STATE_OFF) { disconnect(); state = null; setLink(Link.BLUETOOTH_OFF); }
            } else if (BluetoothDevice.ACTION_BOND_STATE_CHANGED.equals(a)) {
                // Recien emparejado (o desemparejado) en ajustes: reevaluar.
                int s = i.getIntExtra(BluetoothDevice.EXTRA_BOND_STATE, -1);
                if (s == BluetoothDevice.BOND_BONDED && gatt == null) { retry = 0; connectBonded(); }
                if (s == BluetoothDevice.BOND_NONE && findBonded() == null) { disconnect(); state = null; setLink(Link.NOT_PAIRED); }
            } else if (BluetoothDevice.ACTION_ACL_CONNECTED.equals(a) && gatt == null && !stopping) {
                retry = 0; connectBonded();
            }
        }
    };

    private final BluetoothGattCallback callback = new BluetoothGattCallback() {
        @Override public void onConnectionStateChange(BluetoothGatt g, int code, int st) {
            main.post(() -> {
                if (g != gatt) return;
                if (st == BluetoothProfile.STATE_CONNECTED && code == BluetoothGatt.GATT_SUCCESS) {
                    record("Casco conectado; consultando servicios");
                    try { if (!g.discoverServices()) lost("No pudimos consultar los servicios", false); }
                    catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); }
                } else {
                    // 5/8/137 suelen indicar llave de emparejamiento invalida (el casco olvido al telefono).
                    boolean key = code == 5 || code == 137 || code == 15;
                    lost(key ? "El casco rechazo la llave de emparejamiento (" + code + ")" : "Casco desconectado (" + code + ")", key);
                }
            });
        }
        @Override public void onServicesDiscovered(BluetoothGatt g, int code) {
            main.post(() -> {
                if (g != gatt) return;
                BluetoothGattService s = g.getService(SERVICE);
                if (code != BluetoothGatt.GATT_SUCCESS || s == null) { lost("El servicio SIDAM no esta disponible", false); return; }
                status = s.getCharacteristic(STATUS); command = s.getCharacteristic(COMMAND); detector = s.getCharacteristic(DETECTOR);
                if (status == null || command == null || detector == null) { lost("Se requiere firmware fase-4-bonding-09 o posterior", false); return; }
                otaControl = s.getCharacteristic(OTA_CONTROL); otaData = s.getCharacteristic(OTA_DATA); versionChr = s.getCharacteristic(VERSION);
                if (otaControl == null && !cacheRefreshed && refreshCache(g)) {
                    // Android guarda la tabla de servicios de equipos emparejados: tras cambiar el firmware se vuelve a consultar.
                    cacheRefreshed = true; record("Firmware nuevo: volviendo a consultar los servicios");
                    try { if (!g.discoverServices()) lost("No pudimos consultar los servicios", false); } catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); }
                    return;
                }
                if (versionChr == null) firmwareVersion = "anterior a fase-4-ota-11 (sin actualización por Bluetooth)";
                enqueue(() -> subscribe(status)); enqueue(() -> subscribe(detector));
                if (otaControl != null) enqueue(() -> subscribe(otaControl));
                if (versionChr != null) enqueue(() -> read(versionChr));
                enqueue(() -> { retry = 0; setLink(Link.READY); record("Avisos del casco activados"); done(); });
                enqueue(() -> read(status)); enqueue(() -> read(detector));
            });
        }
        @Override public void onDescriptorWrite(BluetoothGatt g, BluetoothGattDescriptor d, int code) {
            main.post(() -> {
                if (g != gatt) return;
                if (code != BluetoothGatt.GATT_SUCCESS) { lost("El casco no acepto la suscripcion (" + code + ")", code == 5 || code == 137); return; }
                done();
            });
        }
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic c, byte[] v) {
            main.post(() -> { if (g == gatt) receive(v); });
        }
        @SuppressWarnings("deprecation") @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic c) {
            if (Build.VERSION.SDK_INT < 33) { byte[] v = c.getValue(); if (v != null) { byte[] copy = v.clone(); main.post(() -> { if (g == gatt) receive(copy); }); } }
        }
        @Override public void onCharacteristicRead(BluetoothGatt g, BluetoothGattCharacteristic c, byte[] v, int code) {
            main.post(() -> readDone(g, v, code));
        }
        @SuppressWarnings("deprecation") @Override public void onCharacteristicRead(BluetoothGatt g, BluetoothGattCharacteristic c, int code) {
            if (Build.VERSION.SDK_INT < 33) { byte[] v = c.getValue(); byte[] copy = v == null ? null : v.clone(); main.post(() -> readDone(g, copy, code)); }
        }
        @Override public void onMtuChanged(BluetoothGatt g, int mtu, int code) {
            main.post(() -> {
                if (g != gatt) return;
                otaChunk = Math.min(500, Math.max(20, (code == BluetoothGatt.GATT_SUCCESS ? mtu : 23) - 3));
                record("MTU " + mtu + ": bloques de " + otaChunk + " bytes");
                done();
            });
        }
        @Override public void onCharacteristicWrite(BluetoothGatt g, BluetoothGattCharacteristic c, int code) {
            main.post(() -> {
                if (g != gatt) return;
                if (OTA_DATA.equals(c.getUuid()) || OTA_CONTROL.equals(c.getUuid())) { otaWriteDone(c.getUuid(), code); return; }
                record(code == BluetoothGatt.GATT_SUCCESS ? "Comando aceptado" : "El casco rechazo el comando (" + code + ")");
                done(); enqueue(() -> read(status));
            });
        }
    };
    private void readDone(BluetoothGatt g, byte[] v, int code) {
        if (g != gatt) return;
        if (code == BluetoothGatt.GATT_SUCCESS && v != null) receive(v);
        else record("No pudimos leer el casco (" + code + ")");
        done();
    }

    // ---------- Cola GATT (una operacion a la vez) ----------
    private void enqueue(Runnable op) { queue.add(op); if (!busy) next(); }
    private void next() {
        Runnable op = queue.poll();
        if (op == null) return;
        busy = true; int token = ++opEpoch; BluetoothGatt expected = gatt;
        main.postDelayed(() -> { if (busy && token == opEpoch && gatt == expected && gatt != null) lost("El casco no respondio", false); }, 8000);
        op.run();
    }
    private void done() { busy = false; opEpoch++; next(); }
    private void subscribe(BluetoothGattCharacteristic c) {
        try {
            BluetoothGattDescriptor d = c.getDescriptor(CCCD);
            if (d == null || !gatt.setCharacteristicNotification(c, true)) { lost("No pudimos activar avisos", false); return; }
            boolean ok;
            if (Build.VERSION.SDK_INT >= 33) ok = gatt.writeDescriptor(d, BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE) == BluetoothStatusCodes.SUCCESS;
            else { d.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE); ok = gatt.writeDescriptor(d); }
            if (!ok) lost("No pudimos solicitar la suscripcion", false);
        } catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); }
    }
    private void read(BluetoothGattCharacteristic c) {
        try { if (gatt == null || c == null || !gatt.readCharacteristic(c)) done(); }
        catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); }
    }
    /** Envia un comando al casco (TEST, SIM, ARM, ARM_SOFT, DISARM, REPLAY, CANCEL:id, RESET:id). */
    void send(String cmd) {
        if (!ready() || command == null) { record("Sin conexion: no enviamos " + cmd); changed(); return; }
        enqueue(() -> {
            byte[] b = cmd.getBytes(StandardCharsets.US_ASCII); boolean ok;
            try {
                if (Build.VERSION.SDK_INT >= 33) ok = gatt.writeCharacteristic(command, b, BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT) == BluetoothStatusCodes.SUCCESS;
                else { command.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT); command.setValue(b); ok = gatt.writeCharacteristic(command); }
            } catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); return; }
            if (ok) record("Enviamos " + cmd); else { record("No pudimos enviar " + cmd); done(); }
        });
    }
    void cancelPrealert() { if (state != null && state.phase.equals("PRE")) send("CANCEL:" + state.id); }
    void finishAlert() { if (state != null && state.phase.equals("ALERT")) send("RESET:" + state.id); }

    // ---------- Actualizacion del firmware por Bluetooth ----------
    /** Revisa que el archivo sea una imagen de SIDAM para ESP32-C3; devuelve su version o null. */
    static String imageVersion(byte[] img) {
        if (img == null || img.length < 256 || (img[0] & 0xFF) != 0xE9) return null;
        int magic = (img[32] & 0xFF) | (img[33] & 0xFF) << 8 | (img[34] & 0xFF) << 16 | (img[35] & 0xFF) << 24;
        if (magic != 0xABCD5432) return null;
        String project = cString(img, 80, 32);
        return project.equals("sidam") ? cString(img, 48, 32) : null;
    }
    private static String cString(byte[] b, int off, int max) {
        int n = 0; while (n < max && b[off + n] != 0) n++;
        return new String(b, off, n, StandardCharsets.US_ASCII);
    }
    boolean otaAvailable() { return ready() && otaControl != null && otaData != null && !otaRunning; }
    void startOta(byte[] img) {
        String v = imageVersion(img);
        if (v == null || !otaAvailable()) { otaStatus = v == null ? "El archivo no es un firmware de SIDAM." : "El casco no admite actualización ahora."; changed(); return; }
        otaImage = img; otaSent = 0; otaWrites = 0; otaTarget = v; otaRunning = true;
        otaStatus = "Preparando envío de " + v + "…"; record("Actualización a " + v + " (" + img.length + " bytes)"); changed();
        enqueue(() -> { try { if (!gatt.requestMtu(247)) done(); } catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); } });
        enqueue(() -> {
            try { gatt.requestConnectionPriority(BluetoothGatt.CONNECTION_PRIORITY_HIGH); } catch (SecurityException ignored) { }
            otaWrite(otaControl, ("BEGIN:" + otaImage.length).getBytes(StandardCharsets.US_ASCII));
        });
    }
    private void otaWrite(BluetoothGattCharacteristic c, byte[] b) {
        if (gatt == null || c == null) { done(); return; }
        boolean ok;
        try {
            if (Build.VERSION.SDK_INT >= 33) ok = gatt.writeCharacteristic(c, b, BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT) == BluetoothStatusCodes.SUCCESS;
            else { c.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT); c.setValue(b); ok = gatt.writeCharacteristic(c); }
        } catch (SecurityException e) { lost("Se perdio el permiso Bluetooth", false); return; }
        if (!ok) { done(); if (otaRunning) otaFail("Android no pudo enviar el bloque"); }
    }
    private void otaWriteDone(UUID which, int code) {
        done();
        if (!otaRunning) return;
        if (code != BluetoothGatt.GATT_SUCCESS) { otaFail("El casco rechazó el bloque (" + code + ")"); return; }
        if (OTA_CONTROL.equals(which) && otaSent >= otaImage.length) return; // END aceptado: llega O:OK y el reinicio
        if (otaSent >= otaImage.length) { enqueue(() -> otaWrite(otaControl, "END".getBytes(StandardCharsets.US_ASCII))); otaStatus = "Verificando la imagen en el casco…"; changed(); return; }
        int n = Math.min(otaChunk, otaImage.length - otaSent);
        byte[] block = Arrays.copyOfRange(otaImage, otaSent, otaSent + n);
        otaSent += n;
        if (++otaWrites % 20 == 0 || otaSent == otaImage.length) {
            otaStatus = String.format(Locale.ROOT, "Enviando %s: %d %% (%d / %d KB)", otaTarget, otaSent * 100L / otaImage.length, otaSent / 1024, otaImage.length / 1024);
            changed();
        }
        enqueue(() -> otaWrite(otaData, block));
    }
    private void otaFail(String why) {
        otaRunning = false; otaImage = null; otaTarget = "";
        otaStatus = "Actualización fallida: " + why + ". El casco sigue con su firmware anterior.";
        record(otaStatus);
        if (otaControl != null) enqueue(() -> otaWrite(otaControl, "ABORT".getBytes(StandardCharsets.US_ASCII)));
        changed();
    }
    /** BluetoothGatt.refresh() (oculto): borra la tabla de servicios guardada de un equipo emparejado. */
    private static boolean refreshCache(BluetoothGatt g) {
        try { Object r = g.getClass().getMethod("refresh").invoke(g); return Boolean.TRUE.equals(r); }
        catch (Exception e) { return false; }
    }

    // ---------- Mensajes del casco ----------
    private void receive(byte[] value) {
        String msg = new String(value, StandardCharsets.US_ASCII);
        if (msg.startsWith("V:")) {
            String v = msg.substring(2);
            if (!v.equals(firmwareVersion)) record("Firmware del casco: " + v);
            if (!otaTarget.isEmpty()) {
                otaStatus = v.equals(otaTarget) ? "Actualizado a " + v + ". El casco la confirma como buena a los 10 s de arrancar con Bluetooth."
                    : "El casco sigue en " + v + " (la versión nueva no se instaló o regresó a la anterior).";
                record(otaStatus); otaTarget = "";
            }
            firmwareVersion = v; changed(); return;
        }
        if (msg.startsWith("O:")) {
            if (msg.startsWith("O:ERR")) { record("El casco rechazó la actualización: " + msg.substring(6)); if (otaRunning) otaFail("El casco rechazó la imagen (" + msg.substring(6) + ")"); }
            else if (msg.equals("O:OK")) { otaRunning = false; otaImage = null; otaStatus = "Imagen verificada. El casco se reinicia con la versión nueva…"; record(otaStatus); changed(); }
            return;
        }
        if (msg.matches("R:((E_)?(CAL|READY|IMPACT|QUIET|COOLDOWN|GAP|LIMIT)|OFF|REPLAY|REPLAY_FAIL)")) {
            String stage = msg.substring(2);
            if (!stage.equals(detectorStatus)) record("Detector: " + stage);
            detectorStatus = stage; changed(); return;
        }
        if (msg.matches("Q:[0-9]{1,3}:[0-9]{1,5}:[0-9]{1,6}:[0-9]{1,5}")) {
            // Salud del sensor cada 5 s (FW 10): no se registra para no llenar el historial.
            String[] q = msg.split(":");
            persist("Salud " + msg);
            health = q[1] + " % lecturas perdidas · " + q[2] + " reinicios del sensor · |a| " + String.format(Locale.ROOT, "%.2f", Integer.parseInt(q[3]) / 1000.0) + " g · giro " + q[4] + " °/s";
            changed(); return;
        }
        if (msg.matches("F:[0-9]{1,2}:[0-9]{1,3}:[0-9]{1,4}:[0-9]{1,3}:[0-9A-F]{1,2}")) {
            lastPattern = describePattern(msg); record("Patrón evaluado · " + lastPattern + " · " + msg); changed(); return;
        }
        PrealertState s = PrealertState.parse(value);
        if (s != null) { applyState(s); return; }
        String ev = EventProtocol.parse(value);
        if (ev == null) { record("Mensaje no reconocido: " + msg); changed(); return; }
        if (!events.add(ev)) return;
        if (events.size() > 1000) { events.clear(); events.add(ev); }
        lastEvent = "Evento de prueba " + ev.substring(11); lastEventTime = System.currentTimeMillis();
        record("Recibimos " + ev);
        if (state == null || state.phase.equals("WATCH")) playSound(false);
        changed();
    }
    private void applyState(PrealertState next) {
        state = next; int epoch = ++stateEpoch;
        String key = (next.fromSoft ? "E:" : next.fromSynthetic ? "T:" : next.fromDetector ? "D:" : "S:") + next.id + ":" + next.phase;
        boolean isNew = !key.equals(soundingKey);
        soundingKey = key;
        switch (next.phase) {
            case "PRE":
                if (isNew) {
                    wakeScreen(); speak(VOICE_PRE, true); vibrate();
                    emergency.lastStatus = ""; emergency.prepareLocation();
                    lastEvent = originText(next) + " · evento " + next.id; lastEventTime = System.currentTimeMillis();
                    record("Prealerta " + next.id + " · " + originText(next));
                    // Abre la pantalla de alerta directamente si Android lo permite.
                    try { startActivity(new Intent(this, AlertActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP)); }
                    catch (RuntimeException ignored) { }
                }
                showAlertNotification(next);
                // La falta de avisos no equivale a vencimiento ni a cancelacion: consultar.
                main.postDelayed(() -> { if (epoch == stateEpoch && gatt != null) enqueue(() -> read(status)); }, 3500);
                break;
            case "ALERT":
                if (isNew) {
                    boolean contact = emergency.armed();
                    // Sin contacto (o aviso desactivado): la voz pide ayuda a quien este cerca y se repite.
                    wakeScreen(); speak(contact ? VOICE_ALERT_CONTACT : VOICE_ALERT_BYSTANDER, !contact); vibrate(); record("Alerta " + next.id + ": el plazo termino");
                    emergency.prepareLocation();
                    // Se deja escuchar el aviso de voz antes de que la llamada tome el audio.
                    final String alertKey = key;
                    main.postDelayed(() -> {
                        if (!alertKey.equals(soundingKey)) return; // se cancelo o finalizo antes
                        record(emergency.trigger(next)); changed();
                    }, contact ? 4500 : 0);
                }
                showAlertNotification(next);
                break;
            case "CANCEL":
                if (isNew) { speak(VOICE_CANCEL, false); record("Prealerta " + next.id + " cancelada (confirmado por el casco)"); }
                cancelAlertNotification(); break;
            default:
                if (isNew) stopSound();
                cancelAlertNotification();
        }
        changed();
    }
    /** F:puntaje:pico_g*10:giro:inclinacion:banderas (FW 10) en texto legible. */
    static String describePattern(String msg) {
        String[] f = msg.split(":");
        int flags = Integer.parseInt(f[5], 16);
        StringBuilder b = new StringBuilder((flags & 1) != 0 ? "dispara" : (flags & 32) != 0 ? "descartado: sin giro"
            : Integer.parseInt(f[1]) >= 5 ? "descartado: sin golpe fuerte, caída ni inclinación" : "descartado: puntaje bajo");
        if ((flags & 64) != 0) b.append(" (sin calma; evaluado a los 6 s)");
        b.append(" · puntaje ").append(f[1])
         .append(" · pico ").append(Integer.parseInt(f[2]) / 10.0).append((flags & 2) != 0 ? "+ g (saturado)" : " g")
         .append(" · giro ").append(f[3]).append(" °/s · inclinación ").append(f[4]).append("°");
        if ((flags & 4) != 0) b.append(" · caída libre");
        if ((flags & 8) != 0) b.append(" · quietud");
        return b.toString();
    }
    static String originText(PrealertState s) {
        return s.fromSoft ? "Ensayo físico suave" : s.fromSynthetic ? "Secuencia sintética" : s.fromDetector ? "Sensor del casco" : "Prealerta de prueba";
    }

    // ---------- Notificaciones ----------
    private void createChannels() {
        NotificationManager nm = getSystemService(NotificationManager.class);
        NotificationChannel st = new NotificationChannel(CH_STATUS, "Conexión con el casco", NotificationManager.IMPORTANCE_LOW);
        st.setDescription("Indica si SIDAM está conectado al casco");
        st.setShowBadge(false);
        NotificationChannel al = new NotificationChannel(CH_ALERT, "Prealerta de accidente", NotificationManager.IMPORTANCE_HIGH);
        al.setDescription("Cuenta regresiva para cancelar una posible alerta");
        al.setSound(null, null); // el sonido lo reproduce el servicio por el canal de alarma
        al.enableVibration(true);
        al.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
        al.setBypassDnd(true);
        nm.createNotificationChannel(st); nm.createNotificationChannel(al);
    }
    private PendingIntent openApp() {
        return PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE);
    }
    private Notification statusNotification() {
        String title, text;
        switch (link) {
            case READY: title = "Casco conectado"; text = detectorText(detectorStatus, true); break;
            case NOT_PAIRED: title = "Casco sin emparejar"; text = "Empareja SIDAM-F3 en Ajustes > Bluetooth"; break;
            case BLUETOOTH_OFF: title = "Bluetooth desactivado"; text = "Actívalo para conectar el casco"; break;
            case NO_PERMISSION: title = "Falta permiso"; text = "Abre SIDAM para conceder dispositivos cercanos"; break;
            case KEY_ERROR: title = "Vuelve a emparejar el casco"; text = "Olvida SIDAM-F3 en ajustes y emparéjalo de nuevo"; break;
            default: title = "Buscando el casco"; text = deviceName.isEmpty() ? "Esperando conexión" : "Esperando a " + deviceName;
        }
        return new Notification.Builder(this, CH_STATUS).setSmallIcon(R.drawable.ic_sidam).setContentTitle(title).setContentText(text)
            .setOngoing(true).setContentIntent(openApp()).setColor(0xFFFEE404).setCategory(Notification.CATEGORY_SERVICE).build();
    }
    private void goForeground() {
        if (Build.VERSION.SDK_INT >= 29) {
            try { startForeground(NOTIF_STATUS, statusNotification(), ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE); }
            catch (RuntimeException e) { record("Android no permitió el servicio en primer plano: " + e.getMessage()); }
        } else startForeground(NOTIF_STATUS, statusNotification());
    }
    private void updateStatusNotification() {
        NotificationManager nm = getSystemService(NotificationManager.class);
        try { nm.notify(NOTIF_STATUS, statusNotification()); } catch (SecurityException ignored) { }
    }
    private void showAlertNotification(PrealertState s) {
        boolean pre = s.phase.equals("PRE");
        PendingIntent full = PendingIntent.getActivity(this, 1, new Intent(this, AlertActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        String cmd = (pre ? "CANCEL:" : "RESET:") + s.id;
        PendingIntent act = PendingIntent.getService(this, 2, commandIntent(this, cmd), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Notification.Builder b = new Notification.Builder(this, CH_ALERT).setSmallIcon(R.drawable.ic_sidam)
            .setContentTitle(pre ? "¿Estás bien? " + s.seconds + " s" : "Alerta de accidente")
            .setContentText(pre ? originText(s) + ". Pulsa el botón del casco o «Estoy bien»." : "El plazo terminó. Finaliza la alerta cuando estés a salvo.")
            .setCategory(Notification.CATEGORY_ALARM).setColor(0xFFE53935).setColorized(true)
            .setOngoing(true).setOnlyAlertOnce(true).setVisibility(Notification.VISIBILITY_PUBLIC)
            .setContentIntent(full).setFullScreenIntent(full, true)
            .addAction(new Notification.Action.Builder(null, pre ? "Estoy bien" : "Finalizar alerta", act).build());
        if (pre) b.setProgress(15, s.seconds, false);
        try { getSystemService(NotificationManager.class).notify(NOTIF_ALERT, b.build()); } catch (SecurityException ignored) { }
    }
    private void cancelAlertNotification() { getSystemService(NotificationManager.class).cancel(NOTIF_ALERT); }

    static String detectorText(String stage, boolean shortForm) {
        if (stage == null || stage.isEmpty()) return "Consultando el detector…";
        boolean soft = stage.startsWith("E_");
        String base = soft ? stage.substring(2) : stage, t;
        switch (base) {
            case "OFF": t = "Detector apagado"; break;
            case "CAL": t = "Preparando el detector"; break; // solo firmware anterior al 10
            case "READY": t = "Detector activo · vigilando"; break;
            case "IMPACT": t = "Movimiento brusco · verificando"; break;
            case "QUIET": t = "Comprobando movimiento posterior"; break;
            case "COOLDOWN": t = "Patrón detectado · pausa de 10 s"; break;
            case "LIMIT": t = "Rango del sensor superado"; break;
            case "REPLAY": t = "Procesando secuencia sintética"; break;
            case "REPLAY_FAIL": t = "La secuencia sintética no terminó"; break;
            default: t = "Esperando datos del sensor";
        }
        return soft ? t + " (ensayo suave)" : t;
    }

    /** Enciende la pantalla aunque este apagada o bloqueada (la alerta se muestra sobre el bloqueo). */
    @SuppressWarnings("deprecation")
    private void wakeScreen() {
        try {
            PowerManager pm = getSystemService(PowerManager.class);
            PowerManager.WakeLock wl = pm.newWakeLock(PowerManager.SCREEN_BRIGHT_WAKE_LOCK | PowerManager.ACQUIRE_CAUSES_WAKEUP
                | PowerManager.ON_AFTER_RELEASE, "sidam:alerta");
            wl.acquire(20000); // la pantalla de alerta mantiene despues FLAG_KEEP_SCREEN_ON
        } catch (RuntimeException ignored) { }
    }

    // ---------- Sonido y vibracion (canal de alarma: suena con la pantalla apagada) ----------
    void playSound(boolean loop) {
        stopSound();
        AudioAttributes attr = new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        focus = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attr).build();
        audio.requestAudioFocus(focus);
        try {
            player = MediaPlayer.create(this, R.raw.aviso, attr, audio.generateAudioSessionId());
            if (player == null) return;
            player.setLooping(loop);
            player.setOnCompletionListener(p -> stopSound());
            player.start();
        } catch (RuntimeException e) { stopSound(); }
    }
    /** Hay intercomunicador o audifonos Bluetooth como salida de audio. */
    private boolean bluetoothAudio() {
        for (AudioDeviceInfo d : audio.getDevices(AudioManager.GET_DEVICES_OUTPUTS)) {
            int t = d.getType();
            if (t == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP || t == AudioDeviceInfo.TYPE_BLUETOOTH_SCO
                || (Build.VERSION.SDK_INT >= 31 && (t == AudioDeviceInfo.TYPE_BLE_HEADSET || t == AudioDeviceInfo.TYPE_BLE_SPEAKER))) return true;
        }
        return false;
    }
    /** Con intercomunicador: canal de navegacion (volumen de la musica, como la voz del GPS).
     *  Sin el: canal de alarma por la bocina, que suena aunque el telefono este en silencio. */
    private AudioAttributes voiceAttributes() {
        int usage = bluetoothAudio() ? AudioAttributes.USAGE_ASSISTANCE_NAVIGATION_GUIDANCE : AudioAttributes.USAGE_ALARM;
        return new AudioAttributes.Builder().setUsage(usage).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
    }
    private AudioAttributes alarmAttributes() {
        return new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
    }
    private void initVoice() {
        tts = new TextToSpeech(this, st -> {
            if (st != TextToSpeech.SUCCESS) { record("Voz no disponible; se usará el pitido"); return; }
            int r = tts.setLanguage(new Locale("es", "MX"));
            if (r < 0) r = tts.setLanguage(new Locale("es"));
            ttsReady = r >= 0;
            if (!ttsReady) { record("Sin voz en español instalada; se usará el pitido"); return; }
            tts.setAudioAttributes(alarmAttributes());
            tts.setSpeechRate(0.95f);
            tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                @Override public void onStart(String id) { }
                @Override public void onDone(String id) { main.post(() -> repeatVoice(id)); }
                @Override public void onError(String id) { main.post(() -> repeatVoice(id)); }
            });
        });
    }
    /** Habla el mensaje por el canal de alarma; con repeat lo repite mientras dure la prealerta. */
    void speak(String text, boolean repeat) {
        stopSound();
        if (!ttsReady) { playSound(repeat); return; }
        voiceText = text; voiceRepeat = repeat;
        AudioAttributes attr = voiceAttributes();
        tts.setAudioAttributes(attr);
        if (attr.getUsage() == AudioAttributes.USAGE_ASSISTANCE_NAVIGATION_GUIDANCE) record("Voz por el intercomunicador (volumen de la música)");
        focus = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK).setAudioAttributes(attr).build();
        audio.requestAudioFocus(focus);
        tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "sidam-" + voiceEpoch);
    }
    private void repeatVoice(String id) {
        if (!id.equals("sidam-" + voiceEpoch)) return; // ya se detuvo o cambio el mensaje
        if (!voiceRepeat) { if (focus != null) { audio.abandonAudioFocusRequest(focus); focus = null; } return; }
        int e = voiceEpoch;
        main.postDelayed(() -> { if (e == voiceEpoch && ttsReady) tts.speak(voiceText, TextToSpeech.QUEUE_FLUSH, null, "sidam-" + e); }, 1200);
    }
    void stopSound() {
        voiceEpoch++;
        if (tts != null && ttsReady) tts.stop();
        if (player != null) { try { player.release(); } catch (RuntimeException ignored) { } player = null; }
        if (focus != null) { audio.abandonAudioFocusRequest(focus); focus = null; }
        if (vibrator != null) vibrator.cancel();
    }
    private void vibrate() {
        if (vibrator != null && vibrator.hasVibrator())
            vibrator.vibrate(VibrationEffect.createWaveform(new long[]{0, 600, 400, 600, 400, 600}, -1));
    }
}
