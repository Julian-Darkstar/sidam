#!/usr/bin/env python3
"""Captura CSV serial y compara los seis ejes sin filtrar y filtrados."""
import argparse
import csv
import math
import time
from collections import deque
from pathlib import Path

FIELDS = ['t_ms', 'ax_raw', 'ay_raw', 'az_raw', 'gx_raw', 'gy_raw', 'gz_raw',
          'ax_g', 'ay_g', 'az_g', 'gx_dps', 'gy_dps', 'gz_dps',
          'ax_f_g', 'ay_f_g', 'az_f_g', 'gx_f_dps', 'gy_f_dps', 'gz_f_dps']


def parse_line(text):
    try:
        values = [float(v) for v in text.strip().split(',')]
    except ValueError:
        return None
    return values if len(values) == len(FIELDS) and all(map(math.isfinite, values)) else None


def figure():
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex=True)
    lines = []
    for i, ax in enumerate(axes.flat):
        ax.set_title(('Aceleración ' if i < 3 else 'Giro ') + 'XYZ'[i % 3])
        ax.set_ylabel('g' if i < 3 else 'grados/s')
        ax.set_xlabel('Tiempo desde arranque (s)')
        ax.grid(True, alpha=.3)
        lines.append((ax.plot([], [], label='Sin filtro', alpha=.55)[0],
                      ax.plot([], [], label='EMA')[0]))
        ax.legend()
    fig.tight_layout(rect=(0, 0, 1, .92))
    return plt, fig, axes, lines


def redraw(rows, axes, lines):
    t = [row[0] / 1000 for row in rows]
    for i, ax in enumerate(axes.flat):
        lines[i][0].set_data(t, [row[7+i] for row in rows])
        lines[i][1].set_data(t, [row[13+i] for row in rows])
        ax.relim()
        ax.autoscale_view()
    if rows:
        last = rows[-1]
        acceleration = last[13:16]
        dominant = max(range(3), key=lambda i: abs(acceleration[i]))
        label = ('+' if acceleration[dominant] >= 0 else '-') + 'XYZ'[dominant]
        axes.flat[0].figure.suptitle(
            f'Aceleración EMA: X={acceleration[0]:+.2f} g   '
            f'Y={acceleration[1]:+.2f} g   Z={acceleration[2]:+.2f} g\n'
            f'Eje dominante: {label} (comprobar alineación y reposo)', fontsize=12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--puerto', help='Ejemplo: /dev/ttyACM0')
    source.add_argument('--archivo', type=Path, help='CSV real ya capturado')
    parser.add_argument('--salida', type=Path, help='Nuevo CSV; no sobrescribe archivos')
    parser.add_argument('--imagen', type=Path, help='Guardar gráfica PNG al terminar')
    duration = parser.add_mutually_exclusive_group()
    duration.add_argument('--segundos', type=float, default=60)
    duration.add_argument('--continuo', action='store_true',
                          help='Capturar hasta cerrar la ventana o pulsar Ctrl+C')
    parser.add_argument('--sin-grafica', action='store_true')
    args = parser.parse_args()
    if args.segundos <= 0:
        parser.error('--segundos debe ser positivo')
    if args.puerto and not args.salida:
        parser.error('--puerto requiere --salida para conservar evidencia')
    if args.archivo and args.salida:
        parser.error('--salida solo se usa con --puerto')
    if args.archivo and args.continuo:
        parser.error('--continuo solo se usa con --puerto')
    if args.sin_grafica and args.imagen:
        parser.error('--imagen requiere gráfica')
    rows = deque(maxlen=500 if args.puerto else None)
    if not args.sin_grafica:
        plt, fig, axes, lines = figure()
    count = 0
    stopped_by_user = False
    if args.archivo:
        with args.archivo.open(newline='') as file:
            reader = csv.reader(file)
            if next(reader, None) != FIELDS:
                parser.error('Cabecera CSV incompatible')
            for record in reader:
                row = parse_line(','.join(record))
                if row is None:
                    parser.error('CSV contiene una fila inválida')
                rows.append(row)
                count += 1
    else:
        import serial
        # Apertura exclusiva del archivo evita reemplazar capturas anteriores.
        with args.salida.open('x', newline='') as file, serial.Serial(args.puerto, 115200, timeout=.1) as port:
            writer = csv.writer(file)
            writer.writerow(FIELDS)
            started = time.monotonic()
            updated = started
            if args.continuo:
                print('Captura continua: cierra la ventana o pulsa Ctrl+C para guardar y terminar.', flush=True)
            try:
                while args.continuo or time.monotonic() - started < args.segundos:
                    if not args.sin_grafica and not plt.fignum_exists(fig.number):
                        stopped_by_user = True
                        break
                    row = parse_line(port.readline().decode('utf-8', errors='replace'))
                    if row is not None:
                        writer.writerow(row)
                        rows.append(row)
                        count += 1
                    if time.monotonic() - updated > .1:
                        file.flush()
                        if not args.sin_grafica:
                            if not plt.fignum_exists(fig.number):
                                stopped_by_user = True
                                break
                            redraw(rows, axes, lines)
                            plt.pause(.001)
                        updated = time.monotonic()
            except KeyboardInterrupt:
                stopped_by_user = True
    if not count:
        raise SystemExit('Sin muestras válidas. Revisar firmware, puerto y cableado; no hay evidencia de adquisición.')
    print(f'{count} muestras válidas. La gráfica en vivo conserva las últimas 500; el CSV conserva todas.')
    if not args.sin_grafica:
        redraw(rows, axes, lines)
        if args.imagen:
            fig.savefig(args.imagen, dpi=160)
        if not stopped_by_user:
            plt.show()
        else:
            plt.close(fig)


if __name__ == '__main__':
    main()
