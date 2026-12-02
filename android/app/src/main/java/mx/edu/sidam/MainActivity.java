package mx.edu.sidam;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import android.widget.*;
import com.google.android.material.button.MaterialButton;
import java.util.ArrayList;
import java.util.List;

/**
 * Pantalla principal (Inicio / Pruebas). No maneja Bluetooth: todo pasa por {@link SidamService},
 * que sigue funcionando con la app cerrada. El casco se empareja en los ajustes de Bluetooth.
 */
public class MainActivity extends Activity implements SidamService.Listener {
    private SidamService service;
    private Ui ui;
    private LinearLayout home, tests, setupCard, alertCard, bgCard;
    private ScrollView scroll;
    private TextView fwText, otaText, contactText;
    private EditText riderField, nameField, phoneField;
    private com.google.android.material.materialswitch.MaterialSwitch contactSwitch;
    private static final int PICK_CONTACT = 43, ASK_EMERGENCY = 11;
    private MaterialButton otaButton;
    private static final int PICK_FIRMWARE = 42;
    private TextView healthText, lastPattern, status, device, detector, setupTitle, setupText, alertText, lastEvent, detTileState, log, bgText;
    private ImageView statusDot;
    private MaterialButton setupButton, tabHome, tabTests, armSoft, disarm, replay, testEvent, simulate, battery, autostart, fullScreen;
    private LinearLayout detTile, simTile;

    private final ServiceConnection conn = new ServiceConnection() {
        @Override public void onServiceConnected(ComponentName n, IBinder b) { service = ((SidamService.LocalBinder) b).service(); service.addListener(MainActivity.this); }
        @Override public void onServiceDisconnected(ComponentName n) { service = null; }
    };

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        ui = new Ui(this);
        getWindow().setStatusBarColor(Ui.BG); getWindow().setNavigationBarColor(Ui.SURFACE);
        LinearLayout root = ui.column(); root.setBackgroundColor(Ui.BG);

        // Encabezado
        LinearLayout header = ui.row(); header.setGravity(Gravity.CENTER_VERTICAL);
        header.setPadding(ui.dp(20), ui.dp(14), ui.dp(12), ui.dp(6));
        ImageView mini = new ImageView(this); mini.setImageResource(R.drawable.sidam_logo_dark); mini.setContentDescription(null);
        header.addView(mini, new LinearLayout.LayoutParams(ui.dp(40), ui.dp(40)));
        TextView brand = new TextView(this); brand.setText("SIDAM"); brand.setTextColor(Ui.TEXT); brand.setTextSize(22);
        brand.setTypeface(android.graphics.Typeface.create("sans-serif-black", android.graphics.Typeface.ITALIC)); brand.setPadding(ui.dp(10), 0, 0, 0);
        header.addView(brand, new LinearLayout.LayoutParams(0, -2, 1f));
        MaterialButton gear = new MaterialButton(this, null, com.google.android.material.R.attr.materialIconButtonStyle);
        gear.setText("⚙"); gear.setTextSize(22); gear.setTextColor(Ui.MUTED); gear.setContentDescription("Ajustes de Bluetooth");
        gear.setOnClickListener(v -> openBluetoothSettings());
        header.addView(gear, new LinearLayout.LayoutParams(ui.dp(52), ui.dp(52)));
        root.addView(header);

        scroll = new ScrollView(this);
        LinearLayout pages = ui.column(); pages.setPadding(ui.dp(16), ui.dp(8), ui.dp(16), ui.dp(16));
        scroll.addView(pages); root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1f));
        home = ui.column(); tests = ui.column(); pages.addView(home); pages.addView(tests);
        buildHome(); buildTests();

        // Barra inferior
        LinearLayout tabs = ui.row(); tabs.setBackgroundColor(Ui.SURFACE); tabs.setPadding(ui.dp(12), ui.dp(6), ui.dp(12), ui.dp(6));
        tabHome = tab(tabs, "Inicio"); tabTests = tab(tabs, "Pruebas");
        tabHome.setOnClickListener(v -> showTab(true)); tabTests.setOnClickListener(v -> showTab(false));
        root.addView(tabs);
        setContentView(root);
        showTab(true);
    }
    private MaterialButton tab(LinearLayout parent, String text) {
        MaterialButton b = new MaterialButton(this, null, com.google.android.material.R.attr.borderlessButtonStyle);
        b.setText(text); b.setAllCaps(false); b.setTextSize(15);
        parent.addView(b, new LinearLayout.LayoutParams(0, ui.dp(52), 1f)); return b;
    }
    private void showTab(boolean h) {
        home.setVisibility(h ? View.VISIBLE : View.GONE); tests.setVisibility(h ? View.GONE : View.VISIBLE);
        tabHome.setTextColor(h ? Ui.ACCENT : Ui.MUTED); tabTests.setTextColor(h ? Ui.MUTED : Ui.ACCENT);
        scroll.scrollTo(0, 0);
    }

    private void buildHome() {
        // Tarjeta principal: casco y estado
        LinearLayout hero = ui.card(home); hero.setGravity(Gravity.CENTER_HORIZONTAL);
        ImageView helmet = new ImageView(this); helmet.setImageResource(R.drawable.sidam_logo_dark);
        helmet.setContentDescription("Casco SIDAM"); helmet.setAdjustViewBounds(true);
        hero.addView(helmet, new LinearLayout.LayoutParams(-1, ui.dp(170)));
        LinearLayout st = ui.row(); st.setGravity(Gravity.CENTER);
        statusDot = new ImageView(this); st.addView(statusDot, new LinearLayout.LayoutParams(ui.dp(12), ui.dp(12)));
        status = new TextView(this); status.setTextColor(Ui.TEXT); status.setTextSize(22); status.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        status.setPadding(ui.dp(10), 0, 0, 0); status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        st.addView(status); hero.addView(st);
        device = ui.label(hero, "", 14, Ui.MUTED, false); device.setGravity(Gravity.CENTER);
        detector = ui.label(hero, "", 16, Ui.TEXT, false); detector.setGravity(Gravity.CENTER);

        // Configuracion pendiente (emparejar, permisos, Bluetooth)
        setupCard = ui.card(home);
        setupTitle = ui.label(setupCard, "", 18, Ui.ACCENT, true);
        setupText = ui.label(setupCard, "", 15, Ui.TEXT, false);
        setupButton = ui.button(setupCard, "", Ui.ACCENT, Ui.BG, this::setupAction);

        // Aviso de prealerta en curso
        alertCard = ui.card(home);
        ((com.google.android.material.card.MaterialCardView) alertCard.getParent()).setCardBackgroundColor(Ui.DANGER);
        alertText = ui.label(alertCard, "", 18, Ui.TEXT, true);
        ui.button(alertCard, "Abrir alerta", Ui.TEXT, Ui.DANGER, () -> startActivity(new Intent(this, AlertActivity.class)));

        // Mosaicos
        LinearLayout tiles = ui.row();
        detTile = tile(tiles, "Detector"); detTileState = (TextView) detTile.getChildAt(1);
        detTile.setOnClickListener(v -> toggleDetector());
        simTile = tile(tiles, "Prueba de alerta"); ((TextView) simTile.getChildAt(1)).setText("Simular");
        simTile.setOnClickListener(v -> { if (service != null) service.send("SIM"); });
        LinearLayout.LayoutParams tl = new LinearLayout.LayoutParams(-1, -2); tl.bottomMargin = ui.dp(12);
        home.addView(tiles, tl);

        LinearLayout ev = ui.card(home);
        ui.label(ev, "Último evento", 14, Ui.MUTED, false);
        lastEvent = ui.label(ev, "Sin eventos", 17, Ui.TEXT, false);
        lastPattern = ui.label(ev, "", 13, Ui.MUTED, false);

        // Contacto de confianza: SMS con ubicacion y llamada si la prealerta no se cancela (nunca 911)
        LinearLayout cc = ui.card(home);
        ui.label(cc, "Contacto de confianza", 18, Ui.ACCENT, true);
        ui.label(cc, "Si no cancelas la prealerta en 15 s, SIDAM le envía un SMS con tu ubicación y lo llama. No se permiten números de emergencia (911).", 14, Ui.MUTED, false);
        riderField = field(cc, "Tu nombre (aparece en el mensaje)", android.text.InputType.TYPE_TEXT_FLAG_CAP_WORDS);
        nameField = field(cc, "Nombre del contacto", android.text.InputType.TYPE_TEXT_FLAG_CAP_WORDS);
        phoneField = field(cc, "Teléfono con lada (10 dígitos)", android.text.InputType.TYPE_CLASS_PHONE);
        ui.button(cc, "Elegir de mis contactos", Ui.SURFACE2, Ui.TEXT, () -> {
            try { startActivityForResult(new Intent(Intent.ACTION_PICK, android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_URI), PICK_CONTACT); }
            catch (ActivityNotFoundException e) { Toast.makeText(this, "No hay app de contactos", Toast.LENGTH_LONG).show(); }
        });
        ui.button(cc, "Guardar contacto", Ui.ACCENT, Ui.BG, this::saveContact);
        contactSwitch = new com.google.android.material.materialswitch.MaterialSwitch(this);
        contactSwitch.setText("Avisar al contacto (SMS + llamada)"); contactSwitch.setTextColor(Ui.TEXT); contactSwitch.setTextSize(15);
        contactSwitch.setOnCheckedChangeListener((b, on) -> { if (service != null && b.isPressed()) { service.emergency.setEnabled(on); onSidamChanged(); } });
        cc.addView(contactSwitch, new LinearLayout.LayoutParams(-1, ui.dp(52)));
        contactText = ui.label(cc, "", 14, Ui.TEXT, false);
        ui.button(cc, "Enviar SMS de prueba", Ui.SURFACE2, Ui.TEXT, () -> {
            if (service == null) return;
            String r = service.emergency.testMessage(); service.record(r); Toast.makeText(this, r, Toast.LENGTH_LONG).show();
        });

        // Segundo plano: optimizacion de bateria, inicio automatico (HyperOS) y pantalla completa
        bgCard = ui.card(home);
        ui.label(bgCard, "Funcionamiento con la app cerrada", 18, Ui.ACCENT, true);
        bgText = ui.label(bgCard, "", 15, Ui.TEXT, false);
        battery = ui.button(bgCard, "Quitar restricción de batería", Ui.SURFACE2, Ui.TEXT, this::requestBattery);
        autostart = ui.button(bgCard, "Permitir inicio automático (Xiaomi)", Ui.SURFACE2, Ui.TEXT, this::openAutostart);
        fullScreen = ui.button(bgCard, "Permitir alerta a pantalla completa", Ui.SURFACE2, Ui.TEXT, this::openFullScreenSettings);
    }
    private EditText field(LinearLayout parent, String hint, int type) {
        EditText e = new EditText(this); e.setHint(hint); e.setTextColor(Ui.TEXT); e.setHintTextColor(Ui.MUTED);
        e.setSingleLine(true); e.setInputType(type == android.text.InputType.TYPE_CLASS_PHONE ? type : android.text.InputType.TYPE_CLASS_TEXT | type);
        e.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Ui.ACCENT));
        parent.addView(e, new LinearLayout.LayoutParams(-1, -2)); return e;
    }
    private void saveContact() {
        if (service == null) return;
        String err = service.emergency.save(riderField.getText().toString(), nameField.getText().toString(), phoneField.getText().toString());
        if (err != null) { Toast.makeText(this, err, Toast.LENGTH_LONG).show(); return; }
        service.record("Contacto de confianza guardado: " + service.emergency.name());
        List<String> need = new ArrayList<>();
        for (String p : Emergency.PERMISSIONS) if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) need.add(p);
        if (!need.isEmpty()) requestPermissions(need.toArray(new String[0]), ASK_EMERGENCY);
        Toast.makeText(this, "Contacto guardado", Toast.LENGTH_SHORT).show();
        onSidamChanged();
    }
    private boolean contactLoaded;
    private void updateContactCard() {
        Emergency em = service.emergency;
        if (!contactLoaded) { riderField.setText(em.rider()); nameField.setText(em.name()); phoneField.setText(em.phone()); contactLoaded = true; }
        contactSwitch.setChecked(em.enabled()); contactSwitch.setEnabled(em.configured());
        String missing = em.missingPermissions();
        contactText.setText(!em.configured() ? "Sin contacto registrado: la alerta no avisa a nadie."
            : !em.enabled() ? "Modo prueba: la alerta NO enviará SMS ni llamará."
            : !missing.isEmpty() ? "Faltan permisos: " + missing + ". Toca «Guardar contacto» para concederlos."
            : "Listo: avisará a " + (em.name().isEmpty() ? em.phone() : em.name() + " (" + em.phone() + ")") + ".");
        contactText.setTextColor(em.armed() && missing.isEmpty() ? Ui.OK : Ui.ACCENT);
    }
    private LinearLayout tile(LinearLayout parent, String title) {
        com.google.android.material.card.MaterialCardView card = new com.google.android.material.card.MaterialCardView(this);
        card.setCardBackgroundColor(Ui.SURFACE); card.setRadius(ui.dp(20)); card.setStrokeWidth(0); card.setCardElevation(0);
        card.setClickable(true); card.setFocusable(true);
        LinearLayout in = ui.column(); in.setPadding(ui.dp(16), ui.dp(16), ui.dp(16), ui.dp(16)); in.setMinimumHeight(ui.dp(108));
        card.addView(in);
        TextView t = new TextView(this); t.setText(title); t.setTextColor(Ui.MUTED); t.setTextSize(14); in.addView(t);
        TextView v = new TextView(this); v.setTextColor(Ui.TEXT); v.setTextSize(24); v.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        v.setPadding(0, ui.dp(10), 0, 0); in.addView(v);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -2, 1f);
        lp.setMarginEnd(parent.getChildCount() == 0 ? ui.dp(6) : 0); if (parent.getChildCount() > 0) lp.setMarginStart(ui.dp(6));
        parent.addView(card, lp);
        // El click lo recibe la tarjeta; se redirige desde el contenedor interno.
        card.setOnClickListener(x -> in.performClick());
        return in;
    }

    private void buildTests() {
        LinearLayout soft = ui.card(tests);
        ui.label(soft, "Ensayo físico suave", 18, Ui.ACCENT, true);
        ui.label(soft, "Umbrales reducidos para probar en mesa: movimiento brusco (1.2 g con giro, o golpe de 2.5 g), seguido de 1.5 s de movimiento suave. Se activa al instante: la placa usa el sesgo ya estimado y lo corrige sola. Cada patrón muestra su puntaje en Inicio.", 14, Ui.MUTED, false);
        armSoft = ui.button(soft, "Activar ensayo suave", Ui.ACCENT, Ui.BG, () -> send("ARM_SOFT"));
        disarm = ui.button(soft, "Apagar detector", Ui.SURFACE2, Ui.TEXT, () -> send("DISARM"));

        LinearLayout other = ui.card(tests);
        ui.label(other, "Pruebas de la cadena completa", 18, Ui.ACCENT, true);
        simulate = ui.button(other, "Simular prealerta", Ui.SURFACE2, Ui.TEXT, () -> send("SIM"));
        replay = ui.button(other, "Secuencia sintética en el detector", Ui.SURFACE2, Ui.TEXT, () -> send("REPLAY"));
        testEvent = ui.button(other, "Evento de prueba", Ui.SURFACE2, Ui.TEXT, () -> send("TEST"));
        ui.button(other, "Probar sonido de alarma", Ui.SURFACE2, Ui.TEXT, () -> { if (service != null) service.playSound(false); });
        ui.button(other, "Detener sonido", Ui.SURFACE2, Ui.TEXT, () -> { if (service != null) service.stopSound(); });

        LinearLayout hc = ui.card(tests);
        ui.label(hc, "Salud del sensor", 18, Ui.ACCENT, true);
        healthText = ui.label(hc, "Esperando el primer reporte del casco (cada 5 s)…", 14, Ui.TEXT, false);

        LinearLayout fw = ui.card(tests);
        ui.label(fw, "Firmware del casco", 18, Ui.ACCENT, true);
        fwText = ui.label(fw, "Versión: —", 14, Ui.TEXT, false);
        otaText = ui.label(fw, "Actualiza el casco por Bluetooth con un archivo .bin de SIDAM. Si la versión nueva falla al arrancar, el casco regresa sola a la anterior.", 13, Ui.MUTED, false);
        otaButton = ui.button(fw, "Actualizar firmware…", Ui.SURFACE2, Ui.TEXT, () -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
            try { startActivityForResult(i, PICK_FIRMWARE); } catch (ActivityNotFoundException e) { Toast.makeText(this, "No hay selector de archivos", Toast.LENGTH_LONG).show(); }
        });

        LinearLayout reg = ui.card(tests);
        ui.label(reg, "Registro", 18, Ui.ACCENT, true);
        log = ui.label(reg, "", 12, Ui.MUTED, false); log.setTextIsSelectable(true);
        ui.button(reg, "Detener SIDAM en este teléfono", Ui.SURFACE2, Ui.TEXT, () -> {
            startService(new Intent(this, SidamService.class).setAction(SidamService.ACTION_STOP));
            Toast.makeText(this, "SIDAM se detuvo. Abre la app para reanudar.", Toast.LENGTH_LONG).show();
        });
    }

    @Override protected void onActivityResult(int rq, int result, Intent data) {
        super.onActivityResult(rq, result, data);
        if (rq == PICK_CONTACT && result == RESULT_OK && data != null && data.getData() != null) {
            try (android.database.Cursor cur = getContentResolver().query(data.getData(), new String[]{
                    android.provider.ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, android.provider.ContactsContract.CommonDataKinds.Phone.NUMBER}, null, null, null)) {
                if (cur != null && cur.moveToFirst()) { nameField.setText(cur.getString(0)); phoneField.setText(cur.getString(1)); }
            } catch (RuntimeException e) { Toast.makeText(this, "No pudimos leer el contacto", Toast.LENGTH_LONG).show(); }
            return;
        }
        if (rq != PICK_FIRMWARE || result != RESULT_OK || data == null || data.getData() == null) return;
        byte[] img;
        try (java.io.InputStream in = getContentResolver().openInputStream(data.getData())) {
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream();
            byte[] buf = new byte[16384]; int n;
            while (in != null && (n = in.read(buf)) > 0) { out.write(buf, 0, n); if (out.size() > 0xF0000) throw new java.io.IOException("demasiado grande"); }
            img = out.toByteArray();
        } catch (java.io.IOException | SecurityException e) { Toast.makeText(this, "No pudimos leer el archivo", Toast.LENGTH_LONG).show(); return; }
        String v = SidamService.imageVersion(img);
        if (v == null) { Toast.makeText(this, "Ese archivo no es un firmware de SIDAM", Toast.LENGTH_LONG).show(); return; }
        final byte[] image = img;
        String current = service == null || service.firmwareVersion.isEmpty() ? "desconocida" : service.firmwareVersion;
        new android.app.AlertDialog.Builder(this)
            .setTitle("Actualizar el casco")
            .setMessage("Versión actual: " + current + "\nVersión nueva: " + v + " (" + image.length / 1024 + " KB)\n\nEl detector se apaga durante el envío (≈1 min). Mantén el casco cerca y encendido.")
            .setPositiveButton("Actualizar", (d, w) -> { if (service != null) service.startOta(image); })
            .setNegativeButton("Cancelar", null).show();
    }

    // ---------- Ciclo de vida ----------
    @Override protected void onStart() {
        super.onStart();
        if (!askPermissions()) startAndBind();
    }
    @Override protected void onResume() { super.onResume(); if (service != null) onSidamChanged(); }
    @Override protected void onStop() {
        if (service != null) { service.removeListener(this); unbindService(conn); service = null; }
        super.onStop();
    }
    private void startAndBind() {
        SidamService.start(this);
        if (service == null) bindService(new Intent(this, SidamService.class), conn, BIND_AUTO_CREATE);
    }
    private boolean askPermissions() {
        List<String> need = new ArrayList<>();
        if (Build.VERSION.SDK_INT >= 31 && checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED)
            need.add(Manifest.permission.BLUETOOTH_CONNECT);
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            need.add(Manifest.permission.POST_NOTIFICATIONS);
        if (need.isEmpty()) return false;
        requestPermissions(need.toArray(new String[0]), 10); return true;
    }
    @Override public void onRequestPermissionsResult(int rq, String[] p, int[] r) {
        super.onRequestPermissionsResult(rq, p, r);
        if (rq == ASK_EMERGENCY) { if (service != null) onSidamChanged(); return; }
        startAndBind(); // el servicio informa si aun falta el permiso de Bluetooth
    }

    // ---------- Estado ----------
    @Override public void onSidamChanged() {
        if (service == null) return;
        SidamService.Link l = service.link;
        boolean ready = l == SidamService.Link.READY;
        PrealertState s = service.state;
        boolean watch = s != null && s.phase.equals("WATCH");
        String det = service.detectorStatus;
        boolean off = det.equals("OFF");

        int color; String text;
        switch (l) {
            case READY: color = Ui.OK; text = "Conectado"; break;
            case CONNECTING: color = Ui.ACCENT; text = "Buscando el casco"; break;
            case KEY_ERROR: color = Ui.DANGER; text = "Emparejamiento inválido"; break;
            default: color = Ui.MUTED; text = "Sin conexión";
        }
        statusDot.setImageDrawable(Ui.dot(color, ui.dp(12))); status.setText(text);
        device.setText(service.deviceName.isEmpty() ? "SIDAM-F3" : service.deviceName);
        detector.setText(ready ? SidamService.detectorText(det, false) : l == SidamService.Link.CONNECTING
            ? "Enciende el casco y acércalo al teléfono. Se conecta solo." : "");

        // Tarjeta de configuracion
        String st = null, sx = null, sb = null;
        switch (l) {
            case NO_PERMISSION: st = "Permiso necesario"; sx = "SIDAM necesita el permiso de dispositivos cercanos para hablar con el casco."; sb = "Conceder permiso"; break;
            case BLUETOOTH_OFF: st = "Bluetooth apagado"; sx = "Activa Bluetooth para conectar el casco."; sb = "Abrir ajustes de Bluetooth"; break;
            case NOT_PAIRED: st = "Empareja tu casco"; sx = "1. Enciende el casco.\n2. Abre Ajustes › Bluetooth y toca «SIDAM-F3» en dispositivos disponibles.\n3. Acepta el emparejamiento. SIDAM se conecta solo, sin abrir esta app."; sb = "Abrir ajustes de Bluetooth"; break;
            case KEY_ERROR: st = "Vuelve a emparejar"; sx = "El casco no reconoce este teléfono (su memoria se borró o se emparejó con otro). En Ajustes › Bluetooth olvida «SIDAM-F3» y emparéjalo de nuevo."; sb = "Abrir ajustes de Bluetooth"; break;
            default: break;
        }
        ((View) setupCard.getParent()).setVisibility(st == null ? View.GONE : View.VISIBLE);
        if (st != null) { setupTitle.setText(st); setupText.setText(sx); setupButton.setText(sb); }

        // Prealerta en curso
        boolean alerting = s != null && (s.phase.equals("PRE") || s.phase.equals("ALERT"));
        ((View) alertCard.getParent()).setVisibility(alerting ? View.VISIBLE : View.GONE);
        if (alerting) alertText.setText(s.phase.equals("PRE") ? "Prealerta: quedan " + s.seconds + " s" : "Alerta activa");

        // Mosaicos
        detTileState.setText(!ready || det.isEmpty() ? "—" : off ? "Apagado" : det.startsWith("E_") ? "Ensayo" : "Activo");
        detTileState.setTextColor(!ready || off ? Ui.MUTED : Ui.ACCENT);
        setTileEnabled(detTile, ready && !det.isEmpty() && (!off || watch));
        setTileEnabled(simTile, ready && s != null && (watch || s.phase.equals("CANCEL")) && !det.equals("REPLAY"));
        lastEvent.setText(service.lastEvent.isEmpty() ? "Sin eventos en esta sesión" :
            service.lastEvent + " · " + android.text.format.DateFormat.format("HH:mm:ss", service.lastEventTime));

        lastPattern.setText(service.lastPattern.isEmpty() ? "" : "Último patrón del detector: " + service.lastPattern);
        lastPattern.setVisibility(service.lastPattern.isEmpty() ? View.GONE : View.VISIBLE);

        // Pruebas
        armSoft.setEnabled(ready && watch && off);
        disarm.setEnabled(ready && !det.isEmpty() && !off);
        disarm.setText(det.equals("REPLAY") ? "Detener secuencia sintética" : det.equals("REPLAY_FAIL") ? "Cerrar prueba fallida" : "Apagar detector");
        simulate.setEnabled(ready && s != null && (watch || s.phase.equals("CANCEL")) && !det.equals("REPLAY"));
        replay.setEnabled(ready && watch && (off || det.equals("REPLAY_FAIL")));
        testEvent.setEnabled(ready && watch && !det.equals("REPLAY"));
        if (!service.health.isEmpty()) healthText.setText(service.health);
        fwText.setText("Versión: " + (service.firmwareVersion.isEmpty() ? "—" : service.firmwareVersion));
        if (!service.otaStatus.isEmpty()) otaText.setText(service.otaStatus);
        otaButton.setEnabled(service.otaAvailable() && watch);
        otaButton.setText(service.otaRunning ? "Actualizando…" : "Actualizar firmware…");
        log.setText(service.history().isEmpty() ? "Sin actividad" : service.history());

        updateBackgroundCard();
        updateContactCard();
    }
    private void setTileEnabled(LinearLayout tile, boolean en) {
        View card = (View) tile.getParent(); card.setEnabled(en); card.setAlpha(en ? 1f : 0.45f);
    }
    private void updateBackgroundCard() {
        PowerManager pm = getSystemService(PowerManager.class);
        boolean batteryOk = pm != null && pm.isIgnoringBatteryOptimizations(getPackageName());
        boolean fsOk = Build.VERSION.SDK_INT < 34 || getSystemService(NotificationManager.class).canUseFullScreenIntent();
        boolean xiaomi = Build.MANUFACTURER.equalsIgnoreCase("Xiaomi") || Build.MANUFACTURER.equalsIgnoreCase("Redmi") || Build.MANUFACTURER.equalsIgnoreCase("POCO");
        battery.setVisibility(batteryOk ? View.GONE : View.VISIBLE);
        fullScreen.setVisibility(fsOk ? View.GONE : View.VISIBLE);
        autostart.setVisibility(xiaomi ? View.VISIBLE : View.GONE);
        bgText.setText(batteryOk && fsOk
            ? (xiaomi ? "Listo. En Xiaomi confirma también el inicio automático para que SIDAM arranque al encender el teléfono." : "Listo: SIDAM sigue conectado con la app cerrada y arranca al encender el teléfono.")
            : "Para que la alerta llegue con la app cerrada y la pantalla bloqueada, permite lo siguiente:");
    }

    // ---------- Acciones ----------
    private void send(String cmd) { if (service != null) service.send(cmd); }
    private void toggleDetector() {
        if (service == null || !service.ready()) return;
        service.send(service.detectorStatus.equals("OFF") ? "ARM" : "DISARM");
    }
    private void setupAction() {
        if (service != null && service.link == SidamService.Link.NO_PERMISSION) {
            if (!askPermissions()) startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName())));
        } else openBluetoothSettings();
    }
    private void openBluetoothSettings() {
        try { startActivity(new Intent(Settings.ACTION_BLUETOOTH_SETTINGS)); } catch (ActivityNotFoundException ignored) { }
    }
    private void requestBattery() {
        try { startActivity(new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:" + getPackageName()))); }
        catch (ActivityNotFoundException e) { startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)); }
    }
    private void openAutostart() {
        Intent i = new Intent().setComponent(new ComponentName("com.miui.securitycenter", "com.miui.permcenter.autostart.AutoStartManagementActivity"));
        try { startActivity(i); }
        catch (RuntimeException e) { startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName()))); }
    }
    private void openFullScreenSettings() {
        if (Build.VERSION.SDK_INT >= 34) {
            try { startActivity(new Intent(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT, Uri.parse("package:" + getPackageName()))); return; }
            catch (ActivityNotFoundException ignored) { }
        }
        startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName()));
    }
}
