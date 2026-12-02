#!/usr/bin/env python3
"""Reune, numera y genera las figuras del reporte final de SIDAM en informe/reporte_final/SIDAM_REPORTE_IMG.

Copia fotos y capturas propias (reducidas a 1600 px como maximo), tapa el numero del contacto
en las capturas de SMS y llamada, recorta las fotos de producto de las capturas de compra,
y genera con matplotlib las graficas de resultados y con Pillow el diagrama de arquitectura.
"""
import csv
import json
import os
import re
import shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = '/home/darkstar/LenguajesDeInterfaz'
S = f'{R}/sidam'
F = f'{R}/SIDAM_FISICO'
CAP = f'{S}/evidencias/fase4/capturas_app'
WEB = f'{S}/informe/reporte_final/fuentes_web'
OUT = f'{S}/informe/reporte_final/SIDAM_REPORTE_IMG'
EVM = f'{S}/docs/evidencias_fase4_2026-12-02_moto'
FONT = '/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf'
YELLOW, DARK, RED, GRAY = '#FEE404', '#191B20', '#E53935', '#6B7280'

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
index = []


def save(img, name, desc, src):
    img = ImageOps.exif_transpose(img)
    if img.mode not in ('RGB', 'L'):
        bg = Image.new('RGB', img.size, 'white')
        bg.paste(img, mask=img.convert('RGBA').split()[3])
        img = bg
    img.thumbnail((1600, 1600))
    path = os.path.join(OUT, name)
    img.save(path, quality=88) if name.endswith('.jpg') else img.save(path)
    index.append((name, desc, src))


def copy(src, name, desc, crop=None):
    im = Image.open(src)
    if crop:
        im = im.crop(crop)
    save(im, name, desc, os.path.relpath(src, R))


def font(size, weight=500):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def mask(im, box):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 12, fill=(38, 41, 49))
    d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), 'número oculto', font=font(30), fill=(156, 160, 170), anchor='mm')
    return im


# ---------- Portada e identidad ----------
copy(f'{S}/assets/identidad/sidam_logo_aprobado.png', 'fig01_logo_sidam.png', 'Logo de SIDAM (portada)')
fis = sorted(os.listdir(f'{F}/06_Producto_Armado'))
fis = [f for f in fis if f.endswith('.jpeg')]
proc = sorted(f for f in os.listdir(f'{F}/06_Producto_Armado/Proceso_Armado') if f.endswith('.jpeg'))
P = lambda i: f'{F}/06_Producto_Armado/{fis[i]}'
Q = lambda i: f'{F}/06_Producto_Armado/Proceso_Armado/{proc[i]}'

# Producto terminado: montaje de cuatro vistas
views = [ImageOps.exif_transpose(Image.open(P(i))).convert('RGB') for i in (1, 3, 4, 5)]
th = [v.resize((600, int(600 * v.height / v.width))) for v in views]
hgt = max(t.height for t in th)
m = Image.new('RGB', (600 * 4 + 30, hgt), 'white')
for k, t in enumerate(th):
    m.paste(t, (k * 610, 0))
save(m, 'fig02_producto_terminado_vistas.jpg', 'Producto terminado: tapa, interruptor, puerto USB-C y base de montaje', '06_Producto_Armado')

# ---------- Marco teorico ----------
copy(f'{S}/informe/diagrama_conexiones/sidam_conexion_i2c_revision.png', 'fig03_diagrama_conexiones_i2c.png', 'Diagrama de conexiones I2C ESP32-C3 / GY-521')

# Diagrama de arquitectura (estilo SIDAM: fondo oscuro, amarillo de marca, rojo solo emergencia)
W, H = 2000, 820
im = Image.new('RGB', (W, H), (14, 15, 18))
d = ImageDraw.Draw(im)
def box(x, y, w, h, title, lines, accent=YELLOW):
    d.rounded_rectangle((x, y, x + w, y + h), 28, fill=(25, 27, 32), outline=accent, width=4)
    d.text((x + 30, y + 26), title, font=font(40, 700), fill=accent)
    for i, l in enumerate(lines):
        d.text((x + 30, y + 92 + i * 46), l, font=font(29), fill=(244, 244, 245))
def arrow(x1, y1, x2, y2, label):
    d.line((x1, y1, x2, y2), fill=(244, 244, 245), width=6)
    d.polygon([(x2, y2), (x2 - 26, y2 - 16), (x2 - 26, y2 + 16)], fill=(244, 244, 245))
    d.text(((x1 + x2) / 2, y1 - 30), label, font=font(26, 600), fill=(156, 160, 170), anchor='mm')
d.text((40, 30), 'SIDAM · arquitectura del sistema', font=font(46, 700), fill=YELLOW)
box(40, 130, 560, 640, 'Casco', ['GY-521 (MPU6500)', '±16 g · ±2000 °/s · 100 Hz', 'I2C 100 kHz → ESP32-C3', 'Ensamblador RISC-V:', '  desempaquetado + |a|²', 'Detector por puntaje', 'Prealerta 15 s · botón', 'BLE cifrado · OTA'])
box(720, 130, 560, 640, 'Teléfono (app)', ['Servicio en primer plano', 'Funciona con la app cerrada', 'Pantalla de alerta', 'Voz por intercomunicador', 'Bitácora en archivo', 'Actualizar firmware', '(OTA)'])
box(1400, 130, 560, 640, 'Contacto', ['SMS con ubicación', '(enlace de Google Maps)', 'Llamada automática', '', 'Testigos: botón 911', 'que solo marca si', 'una persona confirma'], accent=RED)
arrow(600, 450, 718, 450, 'BLE')
arrow(1280, 450, 1398, 450, 'SMS + llamada')
save(im, 'fig04_arquitectura_sistema.png', 'Arquitectura del sistema SIDAM (elaboración propia)', 'generada')

# ---------- Desarrollo: fases 2 y 3 ----------
copy(f'{S}/informe/fotos_circuito/esp32_conexiones.png', 'fig05_fase2_montaje_esp32.png', 'Fase 2: montaje en protoboard (ESP32-C3)')
copy(f'{S}/informe/fotos_circuito/imu_conexiones.png', 'fig06_fase2_montaje_imu.png', 'Fase 2: montaje en protoboard (IMU)')
copy(f'{S}/informe/rubrica/flujo_adquisicion.png', 'fig07_fase2_flujo_adquisicion.png', 'Fase 2: flujo de adquisición')
copy(f'{S}/informe/fase2_reposo.png', 'fig08_fase2_reposo_ema.png', 'Fase 2: reposo con y sin filtro EMA')
copy(f'{S}/informe/rubrica/seis_orientaciones.png', 'fig09_fase2_seis_orientaciones.png', 'Fase 2: verificación de ejes en seis orientaciones')
copy(f'{S}/informe/fase3/secuencia_fisica.png', 'fig10_fase3_secuencia_fisica.png', 'Fase 3: secuencia física del detector')
copy(f'{S}/informe/fase3/nrf_prealerta_alerta.png', 'fig11_fase3_prealerta_ble.png', 'Fase 3: prealerta y alerta vistas por BLE')
copy(f'{CAP}/2026-11-27_03_prealerta_ensayo.jpg', 'fig12_fase3_app_anterior_prealerta.jpg', 'App anterior: prealerta del ensayo (27-nov)')

# ---------- Desarrollo: hardware fase 4 ----------
copy(f'{F}/01_PCB/SIDAM_v1_1_serigrafia_vista.png', 'fig13_pcb_diseno.png', 'Diseño de la PCB v1.1 (60×34 mm)')
pcb_raw = [i for i, f in enumerate(fis) if f.endswith('6.29.07 PM.jpeg')]
copy(P(pcb_raw[0]) if pcb_raw else Q(0), 'fig14_pcb_fresada.jpg', 'PCB fresada por CNC (lado cobre)')
copy(Q(10), 'fig15_soldadura_pcb.jpg', 'Soldadura de componentes en la PCB')
copy(Q(11), 'fig16_pcb_montada.jpg', 'PCB con ESP32-C3, GY-521 y TP4056 montados')
copy(f'{F}/03_Ensamble_y_renders/SIDAM_render_arriba.png', 'fig17_render_ensamble.png', 'Render del ensamble (PCB, batería, interruptor)')
copy(f'{F}/02_Carcasa/SIDAM_caja_v2_planos.png', 'fig18_carcasa_planos.png', 'Planos de la carcasa v2')
copy(Q(0), 'fig19_carcasa_interior.jpg', 'Electrónica dentro de la carcasa impresa')
copy(f'{CAP}/2026-11-30_04_caida_al_piso.jpg', 'fig20_ensayo_caida_piso.jpg', 'Ensayo de caída al piso con la carcasa de prueba (30-nov)')

# ---------- Firmware: ensamblador ----------
fig, ax = plt.subplots(figsize=(7, 3.2), dpi=200)
ax.barh(['Referencia en C', 'Ensamblador RISC-V'], [223, 141], color=[GRAY, YELLOW], edgecolor=DARK)
for y, v in enumerate([223, 141]):
    ax.text(v + 3, y, f'{v} ciclos', va='center', fontsize=11)
ax.set_xlim(0, 260); ax.set_xlabel('Ciclos de reloj por llamada (medido en la placa, 1000 llamadas)')
ax.set_title('sidam_imu_unpack: 37 % menos ciclos que la versión en C', fontsize=12, loc='left')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/fig21_ensamblador_vs_c.png'); plt.close(fig)
index.append(('fig21_ensamblador_vs_c.png', 'Ciclos por llamada: ensamblador frente a C', 'generada'))

# ---------- App ----------
for n, src, desc in [
    ('fig22_app_inicio.jpg', '2026-12-02_09_inicio_conectado_detector_activo.jpg', 'App: Inicio con el casco conectado y el detector activo'),
    ('fig23_app_prealerta.jpg', '2026-12-02_13_prealerta_anillo_14s.jpg', 'App: prealerta con cuenta regresiva y botón «Estoy bien»'),
    ('fig24_app_pruebas_firmware.jpg', '2026-12-02_12_salud_firmware_moto12_registro.jpg', 'App: salud del sensor, firmware y registro'),
    ('fig25_app_selector_firmware.jpg', '2026-12-02_03_selector_firmware.jpg', 'Selector de archivo de firmware para la OTA'),
    ('fig26_ota_40pct.jpg', '2026-12-02_05_ota_40pct.jpg', 'Actualización OTA en curso (40 %)'),
    ('fig27_ota_actualizado.jpg', '2026-12-02_08_ota_actualizado_moto12.jpg', 'OTA terminada: «Actualizado a fase-4-moto-12»'),
    ('fig28_alerta_activa.jpg', '2026-12-02_20_alerta_activa_sms_y_llamada.jpg', 'Alerta activa: SMS enviado y llamada en curso; botón 911 manual'),
    ('fig29_sms_recibido_mapa.jpg', '2026-12-02_23_sms_ubicacion_recibido_mapa.jpg', 'SMS recibido por el contacto con la ubicación'),
    ('fig31_permisos.jpg', '2026-12-02_15_permisos_sms_llamadas_ubicacion.jpg', 'Permisos concedidos a la app'),
]:
    copy(f'{CAP}/{src}', n, desc)
im = Image.open(f'{CAP}/2026-12-02_19_llamada_saliente_contacto.jpg').convert('RGB')
save(mask(im, (440, 470, 800, 565)), 'fig30_llamada_saliente.jpg', 'Llamada saliente automática al contacto (número oculto)', 'capturas_app/_19')
im = Image.open(f'{CAP}/2026-12-02_17_contacto_configurado.jpg').convert('RGB')
im = mask(im, (95, 845, 420, 935)); im = mask(im, (430, 1425, 760, 1485))
save(im, 'fig32_contacto_configurado.jpg', 'Contacto de confianza configurado (número oculto)', 'capturas_app/_17')

# ---------- Resultados: calibracion ----------
fig, ax = plt.subplots(figsize=(8, 3.8), dpi=200)
labels = ['En la mano\n(9 eventos)', 'Montado en casco\n(7 eventos)', 'Recorrido en moto\n(15 eventos)']
before, after = [6 / 9, 6 / 7, 14 / 15], [9 / 9, 7 / 7, 15 / 15]
x = range(3)
ax.bar([i - 0.2 for i in x], [b * 100 for b in before], 0.4, label='Regla anterior', color=GRAY, edgecolor=DARK)
ax.bar([i + 0.2 for i in x], [a * 100 for a in after], 0.4, label='Regla final (FW moto-12)', color=YELLOW, edgecolor=DARK)
for i in x:
    ax.text(i - 0.2, before[i] * 100 + 1.5, f'{before[i]*100:.0f} %', ha='center', fontsize=9)
    ax.text(i + 0.2, after[i] * 100 + 1.5, f'{after[i]*100:.0f} %', ha='center', fontsize=9)
ax.set_xticks(list(x)); ax.set_xticklabels(labels); ax.set_ylim(0, 112); ax.set_ylabel('Clasificación correcta (%)')
ax.set_title('Clasificación del detector por sesión de prueba', loc='left', fontsize=12)
ax.legend(frameon=False, loc='lower right')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/fig33_calibracion_sesiones.png'); plt.close(fig)
index.append(('fig33_calibracion_sesiones.png', 'Clasificación correcta antes y después de cada ajuste', 'generada'))

# ---------- Resultados: recorrido en moto ----------
START = 32287.8
acc, spd = {}, []
for r in csv.DictReader(open(f'{EVM}/gopro/telemetria_gopro.csv')):
    t = float(r['t_video_s'])
    if r['sensor'] == 'ACCL':
        k = int(t)
        acc[k] = max(acc.get(k, 0), float(r['mag']))
    elif r['sensor'] == 'GPS5' and 15 < float(r['x']) < 25:
        spd.append((t, float(r['mag'])))
events = []
for line in open(f'{EVM}/telefono/registros/sidam-2026-12-02.txt', encoding='utf-8'):
    m = re.match(r'(0[89]):(\d\d):(\d\d\.\d+) Patrón evaluado · (.*?) · .*F:(\d+):(\d+):', line)
    if m:
        ts = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) - START
        events.append((ts / 60, 'dispara' in m[4], int(m[6]) / 10))
fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
ks = sorted(acc)
ax.plot([k / 60 for k in ks], [acc[k] for k in ks], color='#30343c', lw=0.6, label='Aceleración GoPro (máx. por segundo)')
ax2 = ax.twinx()
ax2.plot([t / 60 for t, _ in spd[::18]], [v for _, v in spd[::18]], color='#3b82f6', lw=1, alpha=0.7, label='Velocidad GPS')
ax2.set_ylabel('Velocidad (km/h)', color='#3b82f6'); ax2.set_ylim(0, 90)
for tm, fired, pk in events:
    ax.axvline(tm, color=RED if fired else '#c9a800', lw=1.6 if fired else 1, ls='-' if fired else '--')
ax.axvline(-10, color='#c9a800', ls='--', label='Candidato descartado por SIDAM')
ax.axvline(-10, color=RED, label='Falsa alarma (tope), corregida en moto-12')
ax.set_xlim(0, 27.4); ax.set_ylim(0, 8.5)
ax.set_xlabel('Minuto del recorrido (08:58–09:26)'); ax.set_ylabel('|a| GoPro (g)')
ax.set_title('Recorrido en moto: 26 min con el detector activo, 15 candidatos evaluados', loc='left', fontsize=12)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=8, loc='upper left', ncol=2)
fig.tight_layout(); fig.savefig(f'{OUT}/fig34_recorrido_moto_linea_tiempo.png'); plt.close(fig)
index.append(('fig34_recorrido_moto_linea_tiempo.png', 'Línea de tiempo del recorrido: telemetría GoPro y eventos de SIDAM', 'generada'))

# Cuadros del video con el panel de telemetria
import subprocess
V = '/home/darkstar/Vídeos/SIDAM/SIDAM_recorrido_moto_telemetria_2026-12-02.mp4'
for t, n, desc in [(865, 'fig35_video_falsa_alarma.jpg', 'Video con telemetría: prealerta por el tope (09:12:32)'),
                   (842, 'fig36_video_descartado.jpg', 'Video con telemetría: tope descartado por SIDAM (09:12:09)'),
                   (60, 'fig37_video_inicio_recorrido.jpg', 'Video con telemetría: inicio del recorrido')]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libopenh264', '-ss', str(t), '-i', V, '-frames:v', '1',
                          '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', '3', '-'], capture_output=True).stdout
    import io
    save(Image.open(io.BytesIO(raw)), n, desc, 'video con overlay')

# Picos GoPro frente a SIDAM
pairs = [(5.9, 6.69), (3.6, 2.68), (3.9, 3.89), (3.4, 2.77), (4.0, 3.91), (3.9, 7.01), (3.4, 3.49), (4.3, 4.48),
         (3.6, 7.11), (4.3, 3.69), (3.1, 3.69), (5.0, 5.60), (6.9, 5.90), (3.8, 4.10), (3.5, 3.42)]
fig, ax = plt.subplots(figsize=(5.5, 4.2), dpi=200)
ax.scatter([p[0] for p in pairs], [p[1] for p in pairs], s=40, color=YELLOW, edgecolor=DARK, zorder=3)
ax.scatter([3.4], [3.49], s=90, color=RED, edgecolor=DARK, zorder=4, label='Falsa alarma (tope)')
ax.plot([2, 8], [2, 8], color=GRAY, ls=':', lw=1)
ax.set_xlabel('Pico medido por SIDAM (g)'); ax.set_ylabel('Pico medido por la GoPro (g)')
ax.set_xlim(2, 8); ax.set_ylim(2, 8); ax.legend(frameon=False, loc='upper left')
ax.set_title('Picos de cada candidato: SIDAM y GoPro', loc='left', fontsize=11)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/fig38_picos_sidam_vs_gopro.png'); plt.close(fig)
index.append(('fig38_picos_sidam_vs_gopro.png', 'Picos de aceleración de cada candidato: SIDAM frente a GoPro', 'generada'))

# ---------- Costos ----------
items = [('ESP32-C3 SuperMini', 88.95, 88.95), ('TP4056 (paq. 10)', 87.99, 8.80), ('GY-521 (paq. 5)', 268.00, 53.60),
         ('Batería 400 mAh', 84.16, 84.16), ('Botón AU-1013', 2.00, 2.00), ('Switch BTS-09', 9.00, 9.00),
         ('Cable', 8.00, 0.32), ('Carcasa 3D', 130.00, 130.00), ('Carcasa de prueba', 40.00, 0),
         ('Tapa y botón corregidos', 50.00, 50.00), ('Kit bases GoPro', 143.00, 143.00), ('Tornillos e insertos', 20.00, 20.00)]
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
names = [i[0] for i in items][::-1]
ax.barh([y + 0.2 for y in range(len(items))], [i[1] for i in items][::-1], 0.4, color=GRAY, edgecolor=DARK, label='Pagado (desarrollo): $931.10')
ax.barh([y - 0.2 for y in range(len(items))], [i[2] for i in items][::-1], 0.4, color=YELLOW, edgecolor=DARK, label='Usado en un casco: $589.83')
ax.set_yticks(range(len(items))); ax.set_yticklabels(names, fontsize=9); ax.set_xlabel('MXN')
ax.set_title('Costo del prototipo por concepto', loc='left', fontsize=12); ax.legend(frameon=False, loc='lower right')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/fig39_costos_por_concepto.png'); plt.close(fig)
index.append(('fig39_costos_por_concepto.png', 'Costo del prototipo por concepto', 'generada'))

# Miniaturas de componentes para la tabla de costos (cuadradas, fondo blanco)
def thumb(im, name, desc, src):
    im = ImageOps.exif_transpose(im).convert('RGB')
    k = 420 / max(im.size)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    sq = Image.new('RGB', (440, 440), 'white')
    sq.paste(im, ((440 - im.width) // 2, (440 - im.height) // 2))
    sq.save(os.path.join(OUT, name), quality=90)
    index.append((name, desc, src))
EC = f'{S}/informe/evidencia_compra'
for f, n, desc in [('01_esp32_c3_88_95.png', 'c01_esp32c3.jpg', 'ESP32-C3 SuperMini (captura de compra)'),
                   ('02_paquete_tp4056_87_99.png', 'c02_tp4056.jpg', 'TP4056 USB-C (captura de compra)'),
                   ('03_paquete_imu_268_00.png', 'c03_gy521.jpg', 'GY-521 (captura de compra)'),
                   ('04_bateria_84_16.png', 'c04_bateria.jpg', 'Batería LiPo 400 mAh (captura de compra)')]:
    im = Image.open(f'{EC}/{f}')
    thumb(im.crop((40, 30, 164, 154)), n, desc, f'informe/evidencia_compra/{f}')
thumb(Image.open(f'{WEB}/steren_AU-1013.jpg'), 'c05_boton_steren.jpg', 'Botón AU-1013', 'Steren')
thumb(Image.open(f'{WEB}/steren_BTS-09.jpg'), 'c06_switch_steren.jpg', 'Switch BTS-09', 'Steren')
thumb(Image.open(Q(8)), 'c07_cableado.jpg', 'Cableado rojo/negro (foto propia)', 'Proceso_Armado')
thumb(Image.open(P(2)), 'c08_carcasa.jpg', 'Carcasa impresa (foto propia)', '06_Producto_Armado')
thumb(Image.open(f'{CAP}/2026-11-30_01_carcasa_azul_abierta.jpg').crop((0, 420, 1080, 1700)), 'c09_carcasa_prueba.jpg', 'Carcasa de prueba (30-nov)', 'capturas_app')
thumb(Image.open(P(1)), 'c10_tapa_boton.jpg', 'Tapa y botón corregidos (foto propia)', '06_Producto_Armado')
thumb(ImageOps.exif_transpose(Image.open(P(5))), 'c11_bases_gopro.jpg', 'Base de montaje tipo GoPro en el dispositivo (foto propia)', '06_Producto_Armado')
thumb(Image.open(f'{WEB}/commons_tornillo_M4.jpg'), 'c12_tornillo_m4.jpg', 'Tornillo M4 (Afrank99, CC BY-SA 3.0)', 'Wikimedia Commons')
thumb(Image.open(f'{WEB}/commons_inserto_laton.png').convert('RGBA'), 'c13_inserto_laton.jpg', 'Inserto de latón (Dhruvvasoya91, CC BY-SA 4.0)', 'Wikimedia Commons')

with open(f'{OUT}/INDICE.txt', 'w') as f:
    for n, desc, src in sorted(index):
        f.write(f'{n}\t{desc}\t{src}\n')
print(len(index), 'figuras en', OUT)
