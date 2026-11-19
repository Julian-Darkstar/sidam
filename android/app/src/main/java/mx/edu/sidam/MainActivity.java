package mx.edu.sidam;

import android.Manifest;
import android.app.Activity;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.media.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.textview.MaterialTextView;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;

/** Banco de pruebas en primer plano; no detecta ni efectúa llamadas. */
public class MainActivity extends Activity {
    private static final UUID SERVICE = UUID.fromString("7a1d0001-8e10-4b7c-a321-19d8c0f2b601");
    private static final UUID STATUS = UUID.fromString("7a1d0002-8e10-4b7c-a321-19d8c0f2b601");
    private static final UUID COMMAND = UUID.fromString("7a1d0003-8e10-4b7c-a321-19d8c0f2b601");
    private static final UUID CCCD = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    private final Handler main = new Handler(Looper.getMainLooper());
    private final Set<String> addresses = new HashSet<>(), events = new HashSet<>();
    private final StringBuilder history = new StringBuilder();
    private BluetoothAdapter adapter;
    private BluetoothLeScanner scanner;
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic command;
    private boolean ready, scanning, foreground;
    private int scanEpoch;
    private LinearLayout devices;
    private TextView status, last, audioStatus, log;
    private MaterialButton search, disconnect, test, silence;
    private MediaPlayer player;
    private AudioManager audio;
    private AudioFocusRequest focus;

    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
    private TextView text(LinearLayout parent, String value, int size) {
        MaterialTextView view = new MaterialTextView(this);
        view.setText(value); view.setTextSize(size);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.bottomMargin = dp(12); parent.addView(view, lp); return view;
    }
    private MaterialButton button(LinearLayout parent, String label, Runnable action) {
        MaterialButton b = new MaterialButton(this); b.setText(label); b.setMinHeight(dp(48));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2); lp.bottomMargin=dp(8);
        parent.addView(b,lp); b.setOnClickListener(v -> action.run()); return b;
    }
    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        BluetoothManager manager = getSystemService(BluetoothManager.class);
        adapter = manager == null ? null : manager.getAdapter();
        audio = getSystemService(AudioManager.class);
        ScrollView scroll = new ScrollView(this);
        LinearLayout body = new LinearLayout(this); body.setOrientation(LinearLayout.VERTICAL);
        body.setPadding(dp(24),dp(24),dp(24),dp(28)); scroll.addView(body); setContentView(scroll);
        text(body,"SIDAM",32);
        text(body,"Prueba de enlace y sonido",22);
        text(body,"Mantén esta pantalla abierta. Al salir, detenemos el sonido y desconectamos la placa. Esta versión no realiza llamadas.",16);
        status=text(body,"Sin conexión",20); status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        search=button(body,"Buscar placa",this::permissionsAndSearch);
        devices=new LinearLayout(this); devices.setOrientation(LinearLayout.VERTICAL);body.addView(devices);
        disconnect=button(body,"Desconectar",() -> closeConnection("Desconectado por el usuario"));
        text(body,"Último evento",22);
        last=text(body,"Todavía no recibimos eventos de prueba.",18);
        last.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        test=button(body,"Solicitar evento de prueba",this::requestTest);
        text(body,"La placa enviará un aviso después de recibir la solicitud. Es un ensayo; no representa un accidente.",16);
        audioStatus=text(body,"Sonido detenido",18);
        button(body,"Probar sonido del teléfono",() -> playSound("Prueba local de sonido"));
        silence=button(body,"Detener sonido",this::stopSound);
        text(body,"Usamos el volumen multimedia y la salida de audio elegida por Android. Verifica el volumen antes del ensayo.",16);
        text(body,"Registro de esta sesión",22); log=text(body,"Sin actividad",14); log.setTextIsSelectable(true);
        updateButtons();
    }
    @Override protected void onStart() { super.onStart();foreground=true; }
    @Override protected void onStop() {
        foreground=false; stopScan();closeConnection("Sesión detenida al salir de la pantalla");
        super.onStop();
    }
    private void record(String message) {
        String time = new SimpleDateFormat("HH:mm:ss",Locale.ROOT).format(new Date());
        history.insert(0,time+" · "+message+"\n"); if(history.length()>5000)history.setLength(5000);
        log.setText(history.toString());
    }
    private void updateButtons() {
        search.setEnabled(adapter!=null && gatt==null && !scanning);
        disconnect.setEnabled(gatt!=null);test.setEnabled(ready);silence.setEnabled(player!=null);
    }
    private boolean permitted() {
        if(Build.VERSION.SDK_INT>=31) return checkSelfPermission(Manifest.permission.BLUETOOTH_SCAN)==PackageManager.PERMISSION_GRANTED
            && checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT)==PackageManager.PERMISSION_GRANTED;
        return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED;
    }
    private void permissionsAndSearch() {
        if(adapter==null) { status.setText("Este dispositivo no dispone de Bluetooth.");return; }
        if(!permitted()) {
            requestPermissions(Build.VERSION.SDK_INT>=31 ? new String[]{Manifest.permission.BLUETOOTH_SCAN,Manifest.permission.BLUETOOTH_CONNECT}
                : new String[]{Manifest.permission.ACCESS_FINE_LOCATION},10); return;
        }
        if(!adapter.isEnabled()) {
            status.setText("Activa Bluetooth y vuelve a buscar.");
            try { startActivity(new Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE)); }
            catch(SecurityException ex){status.setText("Falta permiso para activar Bluetooth.");} return;
        }
        startScan();
    }
    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results) {
        super.onRequestPermissionsResult(request,permissions,results);
        if(request==10 && foreground) {
            if(permitted())permissionsAndSearch();
            else status.setText("Necesitamos permiso para dispositivos cercanos. Puedes concederlo en los ajustes de la app.");
        }
    }
    private final ScanCallback scanCallback=new ScanCallback() {
        @Override public void onScanResult(int type,ScanResult result) {
            main.post(() -> {
                if(!scanning || !foreground)return;
                BluetoothDevice d=result.getDevice();
                if(!addresses.add(d.getAddress()))return;
                button(devices,"Conectar SIDAM-F3 · "+d.getAddress().substring(12),() -> connect(d));
                status.setText("Placa encontrada. Selecciona la que deseas conectar.");
            });
        }
        @Override public void onScanFailed(int code) {
            main.post(() -> {stopScan();status.setText("No pudimos buscar ("+code+"). Espera y vuelve a intentar.");});
        }
    };
    private void startScan() {
        devices.removeAllViews();addresses.clear();scanner=adapter.getBluetoothLeScanner();
        if(scanner==null){status.setText("Bluetooth no está disponible. Actívalo y vuelve a intentar.");return;}
        scanning=true;int epoch=++scanEpoch;status.setText("Buscando SIDAM-F3 durante 12 segundos…");updateButtons();
        try {
            scanner.startScan(Collections.singletonList(new ScanFilter.Builder().setServiceUuid(new ParcelUuid(SERVICE)).build()),
                new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(),scanCallback);
            main.postDelayed(() -> {if(scanning && epoch==scanEpoch){stopScan();
                status.setText(addresses.isEmpty()?"No encontramos la placa. Comprueba USB, desconecta nRF Connect y vuelve a buscar.":"Selecciona la placa encontrada.");}},12000);
        } catch(SecurityException|IllegalStateException ex){stopScan();status.setText("No pudimos iniciar la búsqueda. Revisa Bluetooth y permisos.");}
    }
    private void stopScan() {
        if(scanning && scanner!=null)try{scanner.stopScan(scanCallback);}catch(SecurityException|IllegalStateException ignored){}
        scanning=false;scanEpoch++;if(search!=null)updateButtons();
    }
    private void connect(BluetoothDevice device) {
        stopScan();devices.removeAllViews();events.clear();
        status.setText("Conectando…");record("Iniciamos conexión a SIDAM-F3");
        try {gatt=device.connectGatt(this,false,callback,BluetoothDevice.TRANSPORT_LE);}
        catch(SecurityException ex){status.setText("Falta permiso de conexión Bluetooth.");return;}
        updateButtons();BluetoothGatt attempt=gatt;
        main.postDelayed(() -> {if(gatt==attempt && !ready)closeConnection("No se completó la conexión en 15 s. Vuelve a intentar.");},15000);
    }
    private final BluetoothGattCallback callback=new BluetoothGattCallback() {
        @Override public void onConnectionStateChange(BluetoothGatt g,int code,int state) {
            main.post(() -> {
                if(g!=gatt)return;
                if(code!=BluetoothGatt.GATT_SUCCESS || state==BluetoothProfile.STATE_DISCONNECTED){closeConnection("Conexión interrumpida ("+code+"). Vuelve a buscar la placa.");return;}
                if(state==BluetoothProfile.STATE_CONNECTED){status.setText("Conectado. Preparando recepción…");try { if(!g.discoverServices())closeConnection("No pudimos consultar los servicios."); } catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");}}
            });
        }
        @Override public void onServicesDiscovered(BluetoothGatt g,int code) {
            main.post(() -> {
                if(g!=gatt)return;
                BluetoothGattService service=g.getService(SERVICE);
                if(code!=BluetoothGatt.GATT_SUCCESS || service==null){closeConnection("El servicio SIDAM no está disponible.");return;}
                BluetoothGattCharacteristic state=service.getCharacteristic(STATUS);
                command=service.getCharacteristic(COMMAND);
                BluetoothGattDescriptor descriptor=state==null?null:state.getDescriptor(CCCD);
                if(state==null || command==null || descriptor==null || (state.getProperties()&BluetoothGattCharacteristic.PROPERTY_NOTIFY)==0){closeConnection("Actualiza el firmware: faltan notificaciones o comandos.");return;}
                try {
                if(!g.setCharacteristicNotification(state,true)){closeConnection("No pudimos activar los avisos.");return;}
                boolean queued;
                if(Build.VERSION.SDK_INT>=33)queued=g.writeDescriptor(descriptor,BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE)==BluetoothStatusCodes.SUCCESS;
                else {descriptor.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE);queued=g.writeDescriptor(descriptor);}
                if(!queued)closeConnection("No pudimos solicitar la suscripción.");
                } catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");}
            });
        }
        @Override public void onDescriptorWrite(BluetoothGatt g,BluetoothGattDescriptor d,int code){main.post(() -> {
            if(g!=gatt || !CCCD.equals(d.getUuid()))return;
            if(code!=BluetoothGatt.GATT_SUCCESS){closeConnection("La placa no aceptó la suscripción.");return;}
            ready=true;status.setText("Conectado · avisos activados");record("Suscripción confirmada");updateButtons();
        });}
        @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value){
            if(STATUS.equals(c.getUuid()))main.post(() -> receive(g,value));
        }
        @SuppressWarnings("deprecation") @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c){
            if(Build.VERSION.SDK_INT<33 && STATUS.equals(c.getUuid())){byte[] v=c.getValue();if(v!=null){byte[] copy=v.clone();main.post(() -> receive(g,copy));}}
        }
        @Override public void onCharacteristicWrite(BluetoothGatt g,BluetoothGattCharacteristic c,int code){main.post(() -> {
            if(g!=gatt)return;
            record(code==BluetoothGatt.GATT_SUCCESS?"TEST aceptado; esperando aviso":"La escritura TEST falló ("+code+")");
            test.setEnabled(ready);
        });}
    };
    private void requestTest() {
        if(!ready || gatt==null || command==null)return;
        byte[] bytes="TEST".getBytes(StandardCharsets.US_ASCII);boolean queued;
        try {
        if(Build.VERSION.SDK_INT>=33)queued=gatt.writeCharacteristic(command,bytes,BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT)==BluetoothStatusCodes.SUCCESS;
        else {command.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT);command.setValue(bytes);queued=gatt.writeCharacteristic(command);}
        } catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");return;}
        if(queued){test.setEnabled(false);record("Solicitamos evento de prueba");
            BluetoothGatt current=gatt;main.postDelayed(() -> {if(gatt==current && ready)test.setEnabled(true);},4000);
        }else record("No pudimos escribir TEST. Vuelve a intentar.");
    }
    private void receive(BluetoothGatt source,byte[] value) {
        if(source!=gatt || !foreground)return;
        String event=EventProtocol.parse(value);
        if(event==null){record("Mensaje no reconocido; no activamos sonido");return;}
        if(!events.add(event)){record("Evento repetido ignorado: "+event);return;}
        if(events.size()>1000){events.clear();events.add(event);}
        last.setText("Evento de prueba recibido\n"+event);record("Recibimos "+event);playSound("Aviso de prueba recibido");
    }
    private void closeConnection(String reason) {
        ready=false;command=null;BluetoothGatt old=gatt;gatt=null;
        if(old!=null){try{old.disconnect();}catch(SecurityException ignored){}try{old.close();}catch(SecurityException ignored){}}
        stopSound();status.setText(reason);updateButtons();record(reason);
    }
    private void playSound(String reason) {
        stopSound();if(!foreground)return;
        AudioAttributes attr=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attr)
            .setOnAudioFocusChangeListener(change -> {if(change<0)main.post(this::stopSound);}).build();
        if(audio.requestAudioFocus(focus)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED){audioStatus.setText("Android no concedió audio. El evento sí quedó en el registro.");return;}
        try {
            player=MediaPlayer.create(this,mx.edu.sidam.R.raw.aviso,attr,0);
            if(player==null)throw new IllegalStateException("Sin reproductor");
            player.setOnCompletionListener(p -> stopSound());player.setOnErrorListener((p,w,e)->{stopSound();audioStatus.setText("No pudimos reproducir el sonido.");return true;});
            player.start();audioStatus.setText(reason+" · sonido de 4 segundos");updateButtons();
            record("Iniciamos audio de prueba; salida elegida por Android");
        }catch(RuntimeException ex){stopSound();audioStatus.setText("No pudimos reproducir el sonido.");}
    }
    private void stopSound() {
        if(player!=null){player.release();player=null;}
        if(focus!=null){audio.abandonAudioFocusRequest(focus);focus=null;}
        if(audioStatus!=null)audioStatus.setText("Sonido detenido");if(silence!=null)updateButtons();
    }
}
