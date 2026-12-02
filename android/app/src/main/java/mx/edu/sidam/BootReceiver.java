package mx.edu.sidam;

import android.content.*;

/** Arranca el servicio al encender el telefono para que SIDAM funcione sin abrir la app. */
public class BootReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
        String a = i.getAction();
        if (Intent.ACTION_BOOT_COMPLETED.equals(a) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)
            || "android.bluetooth.device.action.ACL_CONNECTED".equals(a)) SidamService.start(c);
    }
}
