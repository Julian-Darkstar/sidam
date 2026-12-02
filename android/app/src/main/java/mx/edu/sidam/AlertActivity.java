package mx.edu.sidam;

import android.app.Activity;
import android.content.*;
import android.graphics.*;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.widget.*;
import com.google.android.material.button.MaterialButton;

/** Prealerta a pantalla completa: anillo con la cuenta regresiva y boton ancho «Estoy bien». */
public class AlertActivity extends Activity implements SidamService.Listener {
    private SidamService service;
    private TextView title, hint, origin;
    private Ring ring;
    private MaterialButton action, dial;
    private final Handler main = new Handler(Looper.getMainLooper());

    private final ServiceConnection conn = new ServiceConnection() {
        @Override public void onServiceConnected(ComponentName n, IBinder b) { service = ((SidamService.LocalBinder) b).service(); service.addListener(AlertActivity.this); }
        @Override public void onServiceDisconnected(ComponentName n) { service = null; }
    };

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        if (Build.VERSION.SDK_INT >= 27) { setShowWhenLocked(true); setTurnScreenOn(true); }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        Ui ui = new Ui(this);
        LinearLayout root = ui.column(); root.setGravity(Gravity.CENTER_HORIZONTAL);
        root.setBackgroundColor(Ui.BG); root.setPadding(ui.dp(24), ui.dp(48), ui.dp(24), ui.dp(32));
        title = ui.label(root, "POSIBLE ACCIDENTE", 24, Ui.TEXT, true); title.setGravity(Gravity.CENTER);
        title.setLetterSpacing(0.06f);
        origin = ui.label(root, "", 14, Ui.MUTED, false); origin.setGravity(Gravity.CENTER);
        ring = new Ring(this);
        LinearLayout.LayoutParams rp = new LinearLayout.LayoutParams(ui.dp(240), ui.dp(240));
        rp.topMargin = ui.dp(28); rp.bottomMargin = ui.dp(28); root.addView(ring, rp);
        hint = ui.label(root, "Si estás bien, pulsa el botón del casco o toca «Estoy bien».", 17, Ui.TEXT, false);
        hint.setGravity(Gravity.CENTER);
        hint.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_ASSERTIVE);
        View spacer = new View(this); root.addView(spacer, new LinearLayout.LayoutParams(1, 0, 1f));
        action = ui.button(root, "✓  Estoy bien", Ui.ACCENT, Ui.BG, () -> {
            if (service == null) return;
            if (service.state != null && service.state.phase.equals("ALERT")) service.finishAlert(); else service.cancelPrealert();
            action.setEnabled(false); action.setText("Enviando al casco…");
        });
        action.setMinHeight(ui.dp(64)); action.setTextSize(19);
        // Para testigos: abre el marcador de emergencia con el 911 escrito; solo marca si una persona lo confirma.
        dial = ui.button(root, "Llamar al 911 (marcar manualmente)", Ui.DANGER, Ui.TEXT, this::dialEmergency);
        dial.setVisibility(View.GONE);
        setContentView(root);
    }
    private void dialEmergency() {
        Uri tel = Uri.fromParts("tel", "911", null);
        // Marcador de emergencia: funciona sobre la pantalla de bloqueo. Si no existe, el marcador normal.
        try { startActivity(new Intent("com.android.phone.EmergencyDialer.DIAL", tel)); return; } catch (RuntimeException ignored) { }
        try { startActivity(new Intent(Intent.ACTION_DIAL, tel)); } catch (RuntimeException e) { Toast.makeText(this, "No hay marcador disponible", Toast.LENGTH_LONG).show(); }
    }
    @Override protected void onStart() { super.onStart(); bindService(new Intent(this, SidamService.class), conn, BIND_AUTO_CREATE); }
    @Override protected void onStop() { if (service != null) service.removeListener(this); unbindService(conn); service = null; super.onStop(); }

    @Override public void onSidamChanged() {
        PrealertState s = service == null ? null : service.state;
        if (s == null || service.link != SidamService.Link.READY) {
            title.setText("SIN CONEXIÓN"); hint.setText("Se perdió el estado del casco. La cuenta sigue en el casco; su botón también cancela.");
            ring.set(0, "—", Ui.MUTED); action.setEnabled(false); return;
        }
        origin.setText(SidamService.originText(s) + " · evento " + s.id);
        switch (s.phase) {
            case "PRE":
                dial.setVisibility(View.GONE);
                title.setText("POSIBLE ACCIDENTE"); title.setTextColor(Ui.TEXT);
                ring.set(s.seconds / 15f, String.valueOf(s.seconds), Ui.DANGER);
                hint.setText("Si estás bien, pulsa el botón del casco o toca «Estoy bien».");
                action.setEnabled(true); action.setText("✓  Estoy bien"); break;
            case "ALERT":
                title.setText("ALERTA ACTIVA"); title.setTextColor(Ui.DANGER);
                dial.setVisibility(View.VISIBLE);
                ring.set(1f, "!", Ui.DANGER);
                hint.setText((service.emergency.lastStatus.isEmpty()
                    ? (service.emergency.armed() ? "El plazo terminó. Avisando a tu contacto de confianza…" : "El plazo terminó.")
                    : service.emergency.lastStatus)
                    + "\n\nSi encuentras a esta persona: posible accidente. Llama al 911 con el botón rojo.");
                action.setEnabled(true); action.setText("Finalizar alerta"); break;
            case "CANCEL":
                title.setText("CANCELADA"); title.setTextColor(Ui.OK);
                ring.set(1f, "✓", Ui.OK); hint.setText("El casco confirmó la cancelación.");
                action.setEnabled(false); action.setText("Cancelada");
                main.postDelayed(this::finish, 1800); break;
            default: finish();
        }
    }

    /** Anillo de progreso con el numero al centro. */
    static final class Ring extends View {
        private final Paint track = new Paint(Paint.ANTI_ALIAS_FLAG), arc = new Paint(Paint.ANTI_ALIAS_FLAG),
            big = new Paint(Paint.ANTI_ALIAS_FLAG), small = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final RectF box = new RectF();
        private float fraction; private String label = ""; private boolean seconds;
        Ring(Context c) {
            super(c);
            float d = c.getResources().getDisplayMetrics().density;
            track.setStyle(Paint.Style.STROKE); track.setStrokeWidth(14 * d); track.setColor(Ui.SURFACE2);
            arc.setStyle(Paint.Style.STROKE); arc.setStrokeWidth(14 * d); arc.setStrokeCap(Paint.Cap.ROUND);
            big.setColor(Ui.TEXT); big.setTextAlign(Paint.Align.CENTER); big.setTextSize(78 * d); big.setTypeface(Typeface.DEFAULT_BOLD);
            small.setColor(Ui.MUTED); small.setTextAlign(Paint.Align.CENTER); small.setTextSize(16 * d);
        }
        void set(float f, String l, int color) {
            fraction = Math.max(0, Math.min(1, f)); label = l; arc.setColor(color);
            seconds = l.matches("[0-9]+");
            setContentDescription(seconds ? "Quedan " + l + " segundos" : l); invalidate();
        }
        @Override protected void onDraw(Canvas c) {
            float pad = track.getStrokeWidth();
            box.set(pad, pad, getWidth() - pad, getHeight() - pad);
            c.drawArc(box, 0, 360, false, track);
            c.drawArc(box, -90, 360 * fraction, false, arc);
            float cy = getHeight() / 2f - (big.descent() + big.ascent()) / 2f - (seconds ? 10 : 0);
            c.drawText(label, getWidth() / 2f, cy, big);
            if (seconds) c.drawText("segundos", getWidth() / 2f, cy + small.getTextSize() * 1.8f, small);
        }
    }
}
