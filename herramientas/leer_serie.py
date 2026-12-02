"""Captura el puerto serie de la ESP32-C3 durante N segundos (abrirlo reinicia la placa).
Uso: python herramientas/leer_serie.py SEGUNDOS SALIDA [PUERTO]"""
import serial, sys, time
dur, out = float(sys.argv[1]), sys.argv[2]
s = serial.Serial(); s.port = sys.argv[3] if len(sys.argv) > 3 else '/dev/ttyACM0'
s.baudrate = 115200; s.timeout = 0.2; s.dtr = False; s.rts = False; s.open()
t = time.time(); data = b''
while time.time() - t < dur: data += s.read(4096)
s.close(); open(out, 'wb').write(data); print(len(data), 'bytes')
