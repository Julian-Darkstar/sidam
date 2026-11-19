import mx.edu.sidam.EventProtocol;
import java.nio.charset.StandardCharsets;
public class ProtocolCheck {
 public static void main(String[] args) {
  String[] valid={"TEST_EVENT:0","TEST_EVENT:2","TEST_EVENT:999999"};
  String[] invalid={"LINK_READY","TEST_EVENT:","TEST_EVENT:-1","TEST_EVENT:1000000","TEST_EVENT:2\n","ALERT"," TEST_EVENT:1","TEST_EVENT:1abc"};
  for(String s:valid)if(EventProtocol.parse(s.getBytes(StandardCharsets.US_ASCII))==null)throw new AssertionError(s);
  for(String s:invalid)if(EventProtocol.parse(s.getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError(s);
  System.out.println("11 casos de protocolo correctos; solo eventos de prueba reconocidos activan la ruta de audio.");
 }
}
