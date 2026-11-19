package mx.edu.sidam;

import java.nio.charset.StandardCharsets;
/** Estado de ensayo calculado por la placa; la app no decide el vencimiento. */
public final class PrealertState {
    public final int id, seconds;
    public final String phase;
    private PrealertState(int id,String phase,int seconds) {
        this.id=id;this.phase=phase;this.seconds=seconds;
    }
    public static PrealertState parse(byte[] bytes) {
        String text=new String(bytes,StandardCharsets.US_ASCII);
        if(!text.matches("S:[0-9]{1,6}:(WATCH|PRE|CANCEL|ALERT):[0-9]{1,2}"))return null;
        String[] f=text.split(":");int id=Integer.parseInt(f[1]),seconds=Integer.parseInt(f[3]);
        if(f[2].equals("PRE")) { if(id==0 || seconds<1 || seconds>15)return null; }
        else if(seconds!=0 || (!f[2].equals("WATCH") && id==0))return null;
        return new PrealertState(id,f[2],seconds);
    }
}
