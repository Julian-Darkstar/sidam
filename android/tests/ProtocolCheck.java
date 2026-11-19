import mx.edu.sidam.EventProtocol;
import mx.edu.sidam.PrealertState;
import java.nio.charset.StandardCharsets;
public class ProtocolCheck {
 public static void main(String[] args) {
  String[] valid={"TEST_EVENT:0","TEST_EVENT:2","TEST_EVENT:999999"};
  String[] invalid={"LINK_READY","TEST_EVENT:","TEST_EVENT:-1","TEST_EVENT:1000000","TEST_EVENT:2\n","ALERT"," TEST_EVENT:1","TEST_EVENT:1abc"};
  for(String s:valid)if(EventProtocol.parse(s.getBytes(StandardCharsets.US_ASCII))==null)throw new AssertionError(s);
  for(String s:invalid)if(EventProtocol.parse(s.getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError(s);
  String[] states={"S:0:WATCH:0","S:1:PRE:15","S:1:PRE:1","S:1:CANCEL:0","S:999999:ALERT:0"};
  String[] badStates={"S:0:PRE:15","S:1:PRE:0","S:1:PRE:16","S:1:ALERT:1","S:1:WATCH:3","S:0:CANCEL:0","S:1:BAD:0","S:1000000:PRE:1","S:1:PRE:1\n"};
  for(String s:states)if(PrealertState.parse(s.getBytes(StandardCharsets.US_ASCII))==null)throw new AssertionError(s);
  for(String s:badStates)if(PrealertState.parse(s.getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError(s);
  String[] detected={"D:1:PRE:15","D:1:ALERT:0","D:999999:WATCH:0"};
  String[] badDetected={"D:0:WATCH:0","D:1:PRE:0","D:1:CANCEL:1"};
  for(String s:detected){PrealertState state=PrealertState.parse(s.getBytes(StandardCharsets.US_ASCII));if(state==null || !state.fromDetector)throw new AssertionError(s);}
  for(String s:badDetected)if(PrealertState.parse(s.getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError(s);
  if(PrealertState.parse("S:1:PRE:15".getBytes(StandardCharsets.US_ASCII)).fromDetector)throw new AssertionError("Origen simulado");
  String[] synthetic={"T:1:PRE:15","T:1:CANCEL:0","T:999999:ALERT:0","T:1:WATCH:0"};
  String[] badSynthetic={"T:0:WATCH:0","T:1:PRE:0","T:1:PRE:16","T:1:BAD:0"};
  for(String s:synthetic){PrealertState v=PrealertState.parse(s.getBytes(StandardCharsets.US_ASCII));if(v==null || !v.fromSynthetic || v.fromDetector)throw new AssertionError(s);}
  for(String s:badSynthetic)if(PrealertState.parse(s.getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError(s);
  String[] softStates={"E:1:PRE:15","E:1:CANCEL:0","E:1:ALERT:0","E:1:WATCH:0"};
  for(String v:softStates){PrealertState state=PrealertState.parse(v.getBytes(StandardCharsets.US_ASCII));if(state==null || !state.fromSoft || !state.fromDetector || state.fromSynthetic)throw new AssertionError(v);}
  for(String v:new String[]{"E:0:WATCH:0","E:1:PRE:0","E:1:PRE:16","E:1:CANCEL:1"})if(PrealertState.parse(v.getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError(v);
  for(String v:new String[]{"D:1:PRE:15","S:1:PRE:15","T:1:PRE:15"})if(PrealertState.parse(v.getBytes(StandardCharsets.US_ASCII)).fromSoft)throw new AssertionError(v);
  System.out.println("Origen E: mensajes validos e invalidos y separacion de D/S/T correctos.");
  System.out.println("8 casos T correctos; la secuencia sintetica no se etiqueta como sensor fisico.");
  System.out.println("6 casos de origen D y comprobacion de origen S correctos.");
  System.out.println("14 casos de estado correctos; rangos, fases e identificadores validados.");
  System.out.println("11 casos de protocolo correctos; solo eventos de prueba reconocidos activan la ruta de audio.");
 }
}
