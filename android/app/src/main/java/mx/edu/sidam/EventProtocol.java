package mx.edu.sidam;

import java.nio.charset.StandardCharsets;

/** Los mensajes TEST_EVENT son ensayos solicitados, nunca accidentes reales. */
public final class EventProtocol {
    private EventProtocol() {}
    public static String parse(byte[] value) {
        String text = new String(value, StandardCharsets.US_ASCII);
        return text.matches("TEST_EVENT:[0-9]{1,6}") ? text : null;
    }
}
