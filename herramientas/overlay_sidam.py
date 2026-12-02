#!/usr/bin/env python3
"""Genera el panel de telemetria (GoPro + SIDAM) como video RGBA crudo por stdout.

Uso: overlay_sidam.py telemetria.csv bitacora_sidam.txt inicio_video_s t0 t1 fps > panel.rgba
  inicio_video_s: hora local (s del dia) del instante 0 del video (sincronizado con GPSU).
  t0, t1: tramo del video a renderizar (s). El panel mide W x H (constantes abajo).

No muestra coordenadas GPS: solo velocidad.
"""
import bisect
import csv
import re
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 780, 340
FONT = '/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf'
YELLOW, WHITE, MUTED, RED, GREEN = (254, 228, 4), (244, 244, 245), (170, 174, 184), (229, 57, 53), (61, 220, 132)


def font(size, weight=400):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


F_SMALL, F_MED, F_BIG, F_BOLD = font(20), font(24, 500), font(64, 700), font(24, 700)


def load(csv_path, log_path, start):
    acc, gyr, spd = [], [], []
    for r in csv.DictReader(open(csv_path)):
        t, m = float(r['t_video_s']), float(r['mag'])
        if r['sensor'] == 'ACCL':
            acc.append((t, m))
        elif r['sensor'] == 'GYRO':
            gyr.append((t, m))
        elif 15 < float(r['x']) < 25:  # GPS con fijo (descarta el valor inicial invalido)
            spd.append((t, m))
    events, states = [], []
    for line in open(log_path, encoding='utf-8'):
        m = re.match(r'(\d\d):(\d\d):(\d\d\.\d+) (.*)', line)
        if not m:
            continue
        t = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) - start
        msg = m[4]
        if msg.startswith('Detector: '):
            states.append((t, msg[10:]))
        elif msg.startswith('Patrón evaluado'):
            f = re.search(r'F:(\d+):(\d+):(\d+):(\d+):([0-9A-F]+)', msg)
            fired = '· dispara' in msg
            reason = 'DISPARA (prealerta)' if fired else re.sub(r' \(.*\)', '', msg.split(' · ')[1]).replace('descartado: ', 'descartado · ')
            events.append((t, fired, int(f[1]), int(f[2]) / 10, int(f[3]), int(f[4]), reason))
        elif msg.startswith('Prealerta') and 'cancelada' in msg:
            states.append((t, 'CANCELADA'))
        elif msg.startswith('Prealerta'):
            states.append((t, 'PREALERTA'))
    return acc, gyr, spd, events, states


def window(a, t0, t1):
    i = bisect.bisect_left(a, (t0,))
    j = bisect.bisect_right(a, (t1, 1e18))
    return a[i:j]


def at(a, t):
    i = bisect.bisect_right(a, (t, 1e18)) - 1
    return a[i] if i >= 0 else None


def clock(s):
    s = int(s) % 86400
    return f'{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}'


def bar(d, x, y, w, h, frac, color):
    d.rounded_rectangle((x, y, x + w, y + h), 6, fill=(255, 255, 255, 40))
    if frac > 0:
        d.rounded_rectangle((x, y, x + max(h, int(w * min(1, frac))), y + h), 6, fill=color + (255,))


def render(t, data, start, fps):
    acc, gyr, spd, events, states = data
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 22, fill=(14, 15, 18, 190))
    # Encabezado
    d.text((22, 14), 'SIDAM', font=F_BOLD, fill=YELLOW)
    d.text((112, 16), 'recorrido en moto · 02-dic-2026', font=F_SMALL, fill=MUTED)
    d.text((W - 22, 14), clock(start + t), font=F_MED, fill=WHITE, anchor='ra')
    # Velocidad GPS
    s = at(spd, t)
    d.text((22, 52), f'{s[1]:.0f}' if s and t - s[0] < 2 else '—', font=F_BIG, fill=WHITE)
    d.text((24, 132), 'km/h (GPS GoPro)', font=F_SMALL, fill=MUTED)
    # Aceleracion y giro de la GoPro (maximo del cuadro)
    dt = 1 / fps
    a = max((m for _, m in window(acc, t - dt, t)), default=1.0)
    g = max((m for _, m in window(gyr, t - dt, t)), default=0.0)
    x0 = 250
    d.text((x0, 56), f'Aceleración GoPro  {a:4.1f} g', font=F_SMALL, fill=WHITE)
    bar(d, x0, 86, 500, 14, a / 8, YELLOW if a < 3 else (255, 152, 0))
    d.text((x0, 108), f'Giro GoPro  {g:4.0f} °/s', font=F_SMALL, fill=WHITE)
    bar(d, x0, 138, 500, 14, g / 600, (120, 170, 255))
    # Grafica de los ultimos 12 s de |a| con las evaluaciones de SIDAM
    gx, gy, gw, gh, span = 22, 170, W - 44, 90, 12.0
    d.rounded_rectangle((gx, gy, gx + gw, gy + gh), 10, fill=(255, 255, 255, 18))
    for lvl in (2, 4, 6):
        yy = gy + gh - gh * lvl / 8
        d.line((gx, yy, gx + gw, yy), fill=(255, 255, 255, 35))
        d.text((gx + 4, yy - 14), f'{lvl} g', font=font(13), fill=MUTED)
    pts, n = [], 160
    for k in range(n + 1):
        tt = t - span + span * k / n
        w = window(acc, tt - span / n, tt)
        v = max((m for _, m in w), default=None)
        if v is not None:
            pts.append((gx + gw * k / n, gy + gh - gh * min(v, 8) / 8))
    if len(pts) > 1:
        d.line(pts, fill=YELLOW + (255,), width=3)
    for et, fired, score, pk, dps, tilt, reason in events:
        # marca en el impacto (~1.5-6 s antes de la evaluacion): se usa el instante de evaluacion
        if t - span <= et <= t:
            xx = gx + gw * (et - (t - span)) / span
            d.line((xx, gy, xx, gy + gh), fill=(RED if fired else MUTED) + (255,), width=3)
    # Linea de estado de SIDAM
    st = at(states, t)
    # La cancelacion se muestra 4 s aunque llegue enseguida otro estado del detector.
    canc = next((x for x in reversed(states) if x[1] == 'CANCELADA' and 0 <= t - x[0] < 4), None)
    if canc and not (st and st[1] == 'PREALERTA' and st[0] > canc[0]):
        st = canc
    ev = next((e for e in reversed(events) if 0 <= t - e[0] < 4), None)
    y = 276
    if st and st[1] == 'PREALERTA':
        d.rounded_rectangle((14, y - 6, W - 14, H - 14), 14, fill=RED + (235,))
        d.text((W // 2, y + 16), f'PREALERTA · voz en el intercomunicador · {max(0, 15 - int(t - st[0]))} s',
               font=F_BOLD, fill=WHITE, anchor='mm')
    elif st and st[1] == 'CANCELADA' and t - st[0] < 4:
        d.rounded_rectangle((14, y - 6, W - 14, H - 14), 14, fill=GREEN + (230,))
        d.text((W // 2, y + 16), 'Cancelada con el botón del casco', font=F_BOLD, fill=(14, 15, 18), anchor='mm')
    elif ev:
        _, fired, score, pk, dps, tilt, reason = ev
        d.text((22, y), f'SIDAM: {reason}', font=F_MED, fill=RED if fired else WHITE)
        d.text((22, y + 32), f'puntaje {score} · pico {pk:.1f} g · giro {dps} °/s · inclinación {tilt}°',
               font=F_SMALL, fill=MUTED)
    else:
        name = st[1] if st else 'OFF'
        text = {'OFF': 'detector apagado', 'READY': 'detector activo · vigilando',
                'IMPACT': 'impacto detectado · evaluando…', 'QUIET': 'impacto detectado · evaluando…',
                'COOLDOWN': 'enfriamiento tras alerta', 'CANCELADA': 'detector activo · vigilando'}.get(name, name)
        d.ellipse((22, y + 8, 36, y + 22), fill=(GREEN if name in ('READY', 'CANCELADA') else
                                               (255, 152, 0) if name in ('IMPACT', 'QUIET') else MUTED) + (255,))
        d.text((46, y), f'SIDAM: {text}', font=F_MED, fill=WHITE)
    return img


def main():
    csv_path, log_path, start, t0, t1, fps = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
    data = load(csv_path, log_path, start)
    out = sys.stdout.buffer
    k = 0
    while True:
        t = t0 + k / fps
        if t > t1:
            break
        out.write(render(t, data, start, fps).tobytes())
        k += 1


if __name__ == '__main__':
    main()
