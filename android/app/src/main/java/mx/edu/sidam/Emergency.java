package mx.edu.sidam;

import android.Manifest;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.telecom.TelecomManager;
import android.telephony.SmsManager;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.Locale;

/**
 * Aviso al contacto de confianza cuando la prealerta NO se cancela: SMS con la ubicacion y llamada.
 * Por decision del equipo nunca se marca a servicios de emergencia (911 y similares): esos numeros
 * se rechazan al guardar el contacto.
 */
final class Emergency {
    private static final String PREFS = "contacto_confianza";
    /** Numeros de emergencia que no se aceptan como contacto (Mexico y genericos). */
    private static final String[] BLOCKED = {"911", "112", "066", "060", "065", "080", "089", "088", "999", "000", "110", "119", "118"};

    private final Context c;
    private Location best;
    String lastStatus = "";

    Emergency(Context c) { this.c = c; }

    // ---------- Contacto ----------
    private SharedPreferences prefs() { return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE); }
    String name() { return prefs().getString("nombre", ""); }
    String phone() { return prefs().getString("telefono", ""); }
    String rider() { return prefs().getString("piloto", ""); }
    boolean configured() { return !phone().isEmpty(); }
    /** Interruptor manual: apagado para pruebas, no se envia SMS ni se llama. */
    boolean enabled() { return prefs().getBoolean("activo", true); }
    void setEnabled(boolean on) { prefs().edit().putBoolean("activo", on).apply(); }
    boolean armed() { return configured() && enabled(); }

    /** Valida y guarda; devuelve null si todo bien o el motivo del rechazo. */
    String save(String rider, String name, String phone) {
        String digits = phone.replaceAll("[^0-9+]", "");
        String plain = digits.replace("+", "");
        for (String b : BLOCKED)
            if (plain.equals(b)) return "No se permiten números de emergencia (" + b + "). Registra a una persona de confianza.";
        if (plain.length() < 8) return "El número debe tener al menos 8 dígitos (incluye la lada).";
        prefs().edit().putString("piloto", rider.trim()).putString("nombre", name.trim()).putString("telefono", digits).apply();
        return null;
    }

    // ---------- Permisos ----------
    static final String[] PERMISSIONS = {Manifest.permission.SEND_SMS, Manifest.permission.CALL_PHONE,
        Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION};
    private boolean has(String p) { return c.checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED; }
    String missingPermissions() {
        StringBuilder b = new StringBuilder();
        if (!has(Manifest.permission.SEND_SMS)) b.append("SMS, ");
        if (!has(Manifest.permission.CALL_PHONE)) b.append("llamadas, ");
        if (!has(Manifest.permission.ACCESS_FINE_LOCATION)) b.append("ubicación, ");
        return b.length() == 0 ? "" : b.substring(0, b.length() - 2);
    }

    // ---------- Ubicacion ----------
    /** Se pide al empezar la prealerta (pantalla de alerta visible), para tenerla lista 15 s despues. */
    void prepareLocation() {
        if (!has(Manifest.permission.ACCESS_FINE_LOCATION) && !has(Manifest.permission.ACCESS_COARSE_LOCATION)) return;
        LocationManager lm = c.getSystemService(LocationManager.class);
        if (lm == null) return;
        try {
            for (String p : lm.getProviders(true)) consider(lm.getLastKnownLocation(p));
            if (Build.VERSION.SDK_INT >= 30) {
                for (String p : new String[]{LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER})
                    if (lm.isProviderEnabled(p)) lm.getCurrentLocation(p, null, c.getMainExecutor(), this::consider);
            }
        } catch (SecurityException | IllegalArgumentException ignored) { }
    }
    private void consider(Location l) {
        if (l == null) return;
        long age = System.currentTimeMillis() - l.getTime();
        if (age > 10 * 60 * 1000) return; // mas de 10 min: no representa donde ocurrio
        if (best == null || l.getTime() > best.getTime() + 30000 || l.getAccuracy() < best.getAccuracy()) best = l;
    }

    // ---------- Aviso ----------
    String message(PrealertState s) {
        boolean test = !s.fromDetector || s.fromSynthetic || s.fromSoft;
        String who = rider().isEmpty() ? "el usuario de SIDAM" : rider();
        StringBuilder m = new StringBuilder(test ? "[PRUEBA] " : "");
        m.append("SIDAM: posible accidente de ").append(who)
         .append(". No respondió a la alerta del casco (").append(new SimpleDateFormat("HH:mm", Locale.ROOT).format(new Date())).append("). ");
        if (best != null) {
            m.append(String.format(Locale.ROOT, "Ubicación: https://maps.google.com/?q=%.6f,%.6f (±%.0f m). ",
                best.getLatitude(), best.getLongitude(), best.getAccuracy()));
        } else m.append("Ubicación no disponible. ");
        m.append("Te estamos llamando.");
        return m.toString();
    }

    /** Envia el SMS y luego llama. Devuelve el texto de estado para registro y pantalla. */
    String trigger(PrealertState s) {
        if (!configured()) return lastStatus = "Alerta activa sin contacto de confianza registrado: no se avisó a nadie.";
        if (!enabled()) return lastStatus = "Aviso al contacto desactivado (modo prueba): no se envió SMS ni se llamó.";
        StringBuilder st = new StringBuilder();
        String to = name().isEmpty() ? phone() : name();
        if (has(Manifest.permission.SEND_SMS)) {
            try {
                SmsManager sms = Build.VERSION.SDK_INT >= 31 ? c.getSystemService(SmsManager.class) : SmsManager.getDefault();
                ArrayList<String> parts = sms.divideMessage(message(s));
                sms.sendMultipartTextMessage(phone(), null, parts, null, null);
                st.append("SMS con ").append(best != null ? "ubicación" : "aviso (sin ubicación)").append(" enviado a ").append(to).append(". ");
            } catch (RuntimeException e) { st.append("No se pudo enviar el SMS (").append(e.getClass().getSimpleName()).append("). "); }
        } else st.append("Sin permiso de SMS. ");
        if (has(Manifest.permission.CALL_PHONE)) {
            try {
                TelecomManager tm = c.getSystemService(TelecomManager.class);
                tm.placeCall(Uri.fromParts("tel", phone(), null), new Bundle());
                st.append("Llamando a ").append(to).append(".");
            } catch (RuntimeException e) { st.append("No se pudo llamar (").append(e.getClass().getSimpleName()).append(")."); }
        } else st.append("Sin permiso de llamadas.");
        return lastStatus = st.toString();
    }

    /** SMS de prueba para verificar el numero y el permiso, sin llamar. */
    String testMessage() {
        if (!configured()) return "Primero registra el contacto.";
        if (!has(Manifest.permission.SEND_SMS)) return "Falta el permiso de SMS.";
        prepareLocation();
        try {
            SmsManager sms = Build.VERSION.SDK_INT >= 31 ? c.getSystemService(SmsManager.class) : SmsManager.getDefault();
            String who = rider().isEmpty() ? "un usuario" : rider();
            sms.sendMultipartTextMessage(phone(), null, sms.divideMessage(
                "[PRUEBA] SIDAM: " + who + " te registró como contacto de confianza. Si su casco detecta un accidente y no responde en 15 s, recibirás un SMS con su ubicación y una llamada."), null, null);
            return "SMS de prueba enviado a " + (name().isEmpty() ? phone() : name()) + ".";
        } catch (RuntimeException e) { return "No se pudo enviar el SMS (" + e.getClass().getSimpleName() + ")."; }
    }
}
