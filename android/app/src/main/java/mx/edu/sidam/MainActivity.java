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
    private static final UUID DETECTOR = UUID.fromString("7a1d0004-8e10-4b7c-a321-19d8c0f2b601");
    private static final UUID CCCD = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    private final Handler main = new Handler(Looper.getMainLooper());
    private final Set<String> addresses = new HashSet<>(), events = new HashSet<>();
    private final StringBuilder history = new StringBuilder();
    private BluetoothAdapter adapter;
    private BluetoothLeScanner scanner;
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic command, stateCharacteristic, detectorCharacteristic;
    private String detectorStatus="";
    private PrealertState currentState;
    private boolean busy;
    private int stateEpoch, operationEpoch;
    private String soundingState="";
    private boolean ready, scanning, foreground;
    private int scanEpoch;
    private LinearLayout devices;
    private TextView status, last, audioStatus, log, stateText, detectorText;
    private MaterialButton search, disconnect, test, silence, simulate, cancel, reset, refresh, arm, disarm, replay;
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
        ImageView logo = new ImageView(this);
        logo.setImageResource(R.drawable.sidam_logo);
        logo.setContentDescription("Logo SIDAM con casco amarillo y negro");
        LinearLayout.LayoutParams logoSize = new LinearLayout.LayoutParams(-1,dp(130));
        logoSize.bottomMargin=dp(12); body.addView(logo,logoSize);
        text(body,"Detección experimental y prealerta",22);
        text(body,"Mantén esta pantalla abierta. Al salir, detenemos el sonido y desconectamos la placa. Esta versión no realiza llamadas.",16);
        status=text(body,"Sin conexión",20); status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        stateText=text(body,"Conecta la placa para consultar el estado del ensayo.",24);
        stateText.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        cancel=button(body,"Estoy bien · cancelar prealerta",() -> {
            if(currentState!=null)writeStateCommand("CANCEL:"+currentState.id);
        });
        cancel.setVisibility(View.GONE);
        search=button(body,"Buscar placa",this::permissionsAndSearch);
        devices=new LinearLayout(this); devices.setOrientation(LinearLayout.VERTICAL);body.addView(devices);
        disconnect=button(body,"Desconectar",() -> closeConnection("Desconectado por el usuario"));
        detectorText=text(body,"Detector desactivado hasta consultar la placa.",18);
        arm=button(body,"Activar ensayo físico suave",() -> writeStateCommand("ARM_SOFT"));
        disarm=button(body,"Desactivar detección",() -> writeStateCommand("DISARM"));
        text(body,"Ensayo físico: 1.20 g y giro de 30 grados/s, seguidos de 1.5 s inmóvil. Al activar, deja el montaje quieto unos segundos. Mueve e inclina suavemente, sin golpes ni caídas. No valida accidentes reales. Desactivar el detector no cancela una prealerta ya iniciada.",16);
        replay=button(body,"Probar secuencia sintética en el detector",() -> writeStateCommand("REPLAY"));
        text(body,"Esta prueba procesa datos ficticios con el algoritmo de la placa. Desactiva el detector físico y espera vigilancia. El recorrido tarda unos cuatro segundos antes de la prealerta.",16);
        simulate=button(body,"Iniciar prealerta de prueba",() -> writeStateCommand("SIM"));
        reset=button(body,"Finalizar ensayo y volver a vigilancia",() -> {
            if(currentState!=null)writeStateCommand("RESET:"+currentState.id);
        });
        reset.setVisibility(View.GONE);
        refresh=button(body,"Consultar estado de la placa",this::readState);
        text(body,"La placa cuenta 15 segundos. Cancelar exige confirmación de la placa; perder la conexión no cancela el ensayo.",16);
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
        disconnect.setEnabled(gatt!=null);
        boolean watch=currentState!=null && currentState.phase.equals("WATCH");
        boolean replayRunning=detectorStatus.equals("REPLAY");
        test.setEnabled(ready && !busy && watch && !replayRunning);silence.setEnabled(player!=null);
        if(simulate!=null)simulate.setEnabled(ready && !busy && !replayRunning && currentState!=null &&
            (watch || currentState.phase.equals("CANCEL")));
        if(cancel!=null)cancel.setEnabled(ready && !busy && currentState!=null && currentState.phase.equals("PRE"));
        if(reset!=null)reset.setEnabled(ready && !busy && currentState!=null && currentState.phase.equals("ALERT"));
        if(replay!=null)replay.setEnabled(ready && !busy && watch && (detectorStatus.equals("OFF") || detectorStatus.equals("REPLAY_FAIL")));
        if(refresh!=null)refresh.setEnabled(ready && !busy);
        if(arm!=null)arm.setEnabled(ready && !busy && watch && detectorStatus.equals("OFF"));
        if(disarm!=null)disarm.setEnabled(ready && !busy && !detectorStatus.isEmpty() && !detectorStatus.equals("OFF"));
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
        stopScan();devices.removeAllViews();events.clear();detectorStatus="";currentState=null;soundingState="";busy=false;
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
                stateCharacteristic=service.getCharacteristic(STATUS);
                command=service.getCharacteristic(COMMAND);
                detectorCharacteristic=service.getCharacteristic(DETECTOR);
                if(stateCharacteristic==null || command==null || detectorCharacteristic==null){
                    closeConnection("Esta app requiere el firmware de prueba integrada versión 06.");return;
                }
                subscribe(g,stateCharacteristic);
            });
        }
        @Override public void onDescriptorWrite(BluetoothGatt g,BluetoothGattDescriptor d,int code){main.post(() -> {
            if(g!=gatt || !CCCD.equals(d.getUuid()))return;
            if(code!=BluetoothGatt.GATT_SUCCESS){closeConnection("La placa no aceptó la suscripción.");return;}
            UUID owner=d.getCharacteristic().getUuid();
            if(STATUS.equals(owner)){subscribe(g,detectorCharacteristic);return;}
            if(!DETECTOR.equals(owner))return;
            ready=true;status.setText("Conectado · avisos activados");record("Ambas suscripciones confirmadas");updateButtons();readState();
        });}
        @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value){
            if(STATUS.equals(c.getUuid()) || DETECTOR.equals(c.getUuid()))main.post(() -> receive(g,value));
        }
        @SuppressWarnings("deprecation") @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c){
            if(Build.VERSION.SDK_INT<33 && (STATUS.equals(c.getUuid()) || DETECTOR.equals(c.getUuid()))){byte[] v=c.getValue();if(v!=null){byte[] copy=v.clone();main.post(() -> receive(g,copy));}}
        }
        @Override public void onCharacteristicRead(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value,int code){
            main.post(() -> completeRead(g,c.getUuid(),value,code));
        }
        @SuppressWarnings("deprecation") @Override public void onCharacteristicRead(BluetoothGatt g,BluetoothGattCharacteristic c,int code){
            if(Build.VERSION.SDK_INT<33){byte[] value=c.getValue();main.post(() -> completeRead(g,c.getUuid(),value,code));}
        }
        @Override public void onCharacteristicWrite(BluetoothGatt g,BluetoothGattCharacteristic c,int code){main.post(() -> {
            if(g!=gatt)return;
            record(code==BluetoothGatt.GATT_SUCCESS?"Comando aceptado; consultamos estado":"La placa rechazó el comando ("+code+"). Consultamos estado vigente.");
            busy=false;updateButtons();readState();
        });}
    };
    private void subscribe(BluetoothGatt g,BluetoothGattCharacteristic characteristic) {
        BluetoothGattDescriptor descriptor=characteristic.getDescriptor(CCCD);
        if(descriptor==null || (characteristic.getProperties()&BluetoothGattCharacteristic.PROPERTY_NOTIFY)==0){closeConnection("El firmware no ofrece los avisos necesarios.");return;}
        try {
            if(!g.setCharacteristicNotification(characteristic,true)){closeConnection("No pudimos activar avisos.");return;}
            boolean queued;
            if(Build.VERSION.SDK_INT>=33)queued=g.writeDescriptor(descriptor,BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE)==BluetoothStatusCodes.SUCCESS;
            else {descriptor.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE);queued=g.writeDescriptor(descriptor);}
            if(!queued)closeConnection("No pudimos solicitar la suscripción.");
        }catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");}
    }
    private void requestTest() { writeStateCommand("TEST"); }
    private void writeStateCommand(String value) {
        if(!ready || busy || gatt==null || command==null)return;
        byte[] bytes=value.getBytes(StandardCharsets.US_ASCII);boolean queued;
        try {
            if(Build.VERSION.SDK_INT>=33)queued=gatt.writeCharacteristic(command,bytes,BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT)==BluetoothStatusCodes.SUCCESS;
            else {command.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT);command.setValue(bytes);queued=gatt.writeCharacteristic(command);}
        }catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");return;}
        if(queued){busy=true;updateButtons();record("Enviamos "+value+"; esperamos respuesta de la placa");operationTimeout();}
        else record("No pudimos enviar el comando. Vuelve a intentar.");
    }
    private void operationTimeout() {
        BluetoothGatt expected=gatt;int token=++operationEpoch;
        main.postDelayed(() -> {if(gatt==expected && busy && token==operationEpoch)closeConnection("La placa no respondió. Reconecta para consultar el estado vigente.");},6000);
    }
    private void readState() {
        if(!ready || busy || gatt==null || stateCharacteristic==null)return;
        try {
            if(gatt.readCharacteristic(stateCharacteristic)){busy=true;updateButtons();operationTimeout();}
            else record("No pudimos consultar estado; vuelve a intentar.");
        }catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");}
    }
    private void completeRead(BluetoothGatt g,UUID characteristic,byte[] value,int code) {
        if(g!=gatt)return;
        busy=false;updateButtons();
        if(code==BluetoothGatt.GATT_SUCCESS && value!=null)receive(g,value);
        else record("No pudimos leer el estado de la placa ("+code+")");
        if(STATUS.equals(characteristic))readDetector();
    }
    private void readDetector() {
        if(!ready || busy || gatt==null || detectorCharacteristic==null)return;
        try {
            if(gatt.readCharacteristic(detectorCharacteristic)){busy=true;updateButtons();operationTimeout();}
            else record("No pudimos consultar el detector; vuelve a intentar.");
        }catch(SecurityException ex){closeConnection("Se perdió el permiso Bluetooth.");}
    }
    private void receive(BluetoothGatt source,byte[] value) {
        if(source!=gatt || !foreground)return;
        String message=new String(value,StandardCharsets.US_ASCII);
        if(message.matches("R:((E_)?(CAL|READY|IMPACT|QUIET|COOLDOWN|GAP|LIMIT)|OFF|REPLAY|REPLAY_FAIL)")) {
            String stage=message.substring(2);
            if(!stage.equals(detectorStatus))record("Detector: "+stage);
            detectorStatus=stage;
            disarm.setText(stage.equals("REPLAY")?"Detener secuencia sintética":stage.equals("REPLAY_FAIL")?"Cerrar prueba fallida":"Desactivar detección");
            boolean soft=stage.startsWith("E_");
            switch(soft?stage.substring(2):stage) {
            case "REPLAY_FAIL":detectorText.setText("La secuencia sintética no completó el ensayo. Puedes repetirla o cerrar la prueba; no se generó prealerta.");break;
            case "REPLAY":detectorText.setText("Procesando secuencia sintética · no son lecturas del sensor");break;
            case "OFF":detectorText.setText("Detector desactivado");break;
            case "CAL":detectorText.setText("Estimando sesgo · deja el montaje inmóvil unos segundos");break;
            case "READY":detectorText.setText("Detector experimental activo · esperando una secuencia");break;
            case "IMPACT":detectorText.setText("Candidato de aceleración · verificando giro y reposo");break;
            case "QUIET":detectorText.setText("Comprobando inmovilidad después del movimiento");break;
            case "COOLDOWN":detectorText.setText("Patrón encontrado · pausa de 10 segundos entre secuencias");break;
            case "LIMIT":detectorText.setText("Rango del sensor superado · necesitamos reposo de nuevo");break;
            default:detectorText.setText("Faltan datos del sensor · esperando recuperar la lectura");break;
            }
            if(soft)detectorText.setText("Ensayo físico suave · "+detectorText.getText());
            updateButtons();return;
        }
        PrealertState snapshot=PrealertState.parse(value);
        if(snapshot!=null){applyState(snapshot);return;}
        String event=EventProtocol.parse(value);
        if(event==null){
            if(new String(value,StandardCharsets.US_ASCII).equals("LINK_READY"))
                closeConnection("Esta app requiere el firmware de prueba integrada versión 06.");
            else record("Mensaje no reconocido; no activamos sonido");return;
        }
        if(!events.add(event)){record("Evento repetido ignorado: "+event);return;}
        if(events.size()>1000){events.clear();events.add(event);}
        last.setText("Evento de prueba recibido\n"+event);record("Recibimos "+event);
        if(currentState==null || currentState.phase.equals("WATCH"))playSound("Aviso de prueba recibido");
    }
    private void applyState(PrealertState next) {
        currentState=next;int epoch=++stateEpoch;
        String key=(next.fromSoft?"E:":next.fromSynthetic?"T:":next.fromDetector?"D:":"S:")+next.id+":"+next.phase;
        boolean changed=!key.equals(soundingState);
        cancel.setVisibility(next.phase.equals("PRE")?View.VISIBLE:View.GONE);
        reset.setVisibility(next.phase.equals("ALERT")?View.VISIBLE:View.GONE);
        switch(next.phase) {
        case "PRE":
            stateText.setText((next.fromSoft?"Prealerta de ensayo físico suave":next.fromSynthetic?"Prealerta por datos sintéticos":next.fromDetector?"Posible evento del sensor":"Prealerta de prueba")+"\n¿Estás bien? Quedan "+next.seconds+" segundos");
            if(changed)playSound(next.fromSoft?"Ensayo físico con umbrales reducidos":next.fromSynthetic?"Ensayo integrado con datos sintéticos":next.fromDetector?"Prealerta experimental del sensor":"Prealerta de ensayo",true);
            // La falta de avisos no equivale a vencimiento ni a cancelación.
            main.postDelayed(() -> {
                if(foreground && gatt!=null && epoch==stateEpoch){
                    stopSound();stateText.setText("El estado dejó de actualizarse. Consulta la placa.");readState();
                }
            },3500);
            break;
        case "CANCEL":
            stopSound();stateText.setText("Cancelación confirmada por la placa");break;
        case "ALERT":
            if(changed){stopSound();playSound("Plazo agotado en el ensayo");}
            stateText.setText((next.fromSoft?"Alerta de ensayo físico suave":next.fromSynthetic?"Alerta de ensayo con datos sintéticos":next.fromDetector?"Alerta experimental del sensor":"Alerta de prueba confirmada")+"\nEl plazo terminó. No se realizó ninguna llamada.");break;
        default:
            if(changed)stopSound();stateText.setText("Vigilancia\nPuedes activar el detector o simular una prealerta.");break;
        }
        if(changed && next.phase.equals("PRE"))
            last.setText("Evento "+next.id+" · "+(next.fromSoft?"sensor real con umbrales reducidos":next.fromSynthetic?"secuencia sintética":next.fromDetector?"patrón experimental del sensor":"prealerta iniciada por botón"));
        soundingState=key;
        if(changed)record("Estado de la placa: "+next.phase+" · evento "+next.id+" · origen "+(next.fromSoft?"ensayo físico con umbrales reducidos":next.fromSynthetic?"datos sintéticos procesados por el detector":next.fromDetector?"sensor experimental":"simulación directa"));
        updateButtons();
    }
    private void closeConnection(String reason) {
        ready=false;busy=false;operationEpoch++;command=null;stateCharacteristic=null;detectorCharacteristic=null;detectorStatus="";
        if(detectorText!=null)detectorText.setText("Detector sin estado actualizado. Consulta al reconectar.");BluetoothGatt old=gatt;gatt=null;
        currentState=null;stateEpoch++;soundingState="";
        if(cancel!=null)cancel.setVisibility(View.GONE);if(reset!=null)reset.setVisibility(View.GONE);
        if(stateText!=null)stateText.setText("Sin estado actualizado. El ensayo en la placa puede continuar; reconecta para consultarlo.");
        if(old!=null){try{old.disconnect();}catch(SecurityException ignored){}try{old.close();}catch(SecurityException ignored){}}
        stopSound();status.setText(reason);updateButtons();record(reason);
    }
    private void playSound(String reason) { playSound(reason,false); }
    private void playSound(String reason, boolean loop) {
        stopSound();if(!foreground)return;
        AudioAttributes attr=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attr)
            .setOnAudioFocusChangeListener(change -> {if(change<0)main.post(this::stopSound);}).build();
        if(audio.requestAudioFocus(focus)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED){audioStatus.setText("Android no concedió audio. El evento sí quedó en el registro.");return;}
        try {
            player=MediaPlayer.create(this,mx.edu.sidam.R.raw.aviso,attr,0);
            if(player==null)throw new IllegalStateException("Sin reproductor");
            player.setOnCompletionListener(p -> stopSound());player.setOnErrorListener((p,w,e)->{stopSound();audioStatus.setText("No pudimos reproducir el sonido.");return true;});
            player.setLooping(loop);player.start();audioStatus.setText(loop?reason:reason+" · sonido de 4 segundos");updateButtons();
            record("Iniciamos audio de prueba; salida elegida por Android");
        }catch(RuntimeException ex){stopSound();audioStatus.setText("No pudimos reproducir el sonido.");}
    }
    private void stopSound() {
        if(player!=null){player.release();player=null;}
        if(focus!=null){audio.abandonAudioFocusRequest(focus);focus=null;}
        if(audioStatus!=null)audioStatus.setText("Sonido detenido");if(silence!=null)updateButtons();
    }
}
