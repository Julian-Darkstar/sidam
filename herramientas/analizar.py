#!/usr/bin/env python3
"""Resume una captura de reposo; no certifica detección de accidentes."""
import argparse
import math
import statistics as st
from pathlib import Path
from visualizar import FIELDS, parse_line


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archivo', type=Path)
    args = p.parse_args()
    lines = args.archivo.read_text().splitlines()
    if not lines or lines[0].split(',') != FIELDS:
        p.error('Cabecera incompatible')
    rows = [parse_line(line) for line in lines[1:] if line.strip()]
    if not rows or any(row is None for row in rows):
        p.error('No hay datos o existen filas inválidas')
    intervals = [b[0]-a[0] for a,b in zip(rows, rows[1:])]
    if any(dt <= 0 for dt in intervals):
        p.error('Timestamps no crecientes: separar capturas tras cada reinicio')
    resting = [row for row in rows if row[0] >= rows[0][0] + 1000]
    if len(resting) < 2 or not intervals:
        p.error('Se requieren al menos dos muestras después del primer segundo')
    print('Usar estos valores solo si la captura corresponde a reposo.')
    print(f'Muestras: {len(rows)}; duración: {(rows[-1][0]-rows[0][0])/1000:.3f} s')
    print(f'Intervalo mediano: {st.median(intervals):.3f} ms; máximo: {max(intervals):.3f} ms; huecos >40 ms: {sum(x>40 for x in intervals)}')
    norm = [math.sqrt(sum(x*x for x in row[7:10])) for row in resting]
    print(f'Mediana de magnitud: {st.median(norm):.5f} g')
    print('Eje,media_sin_EMA,std_sin_EMA,std_EMA,atenuacion_porcentaje')
    for i in range(6):
        values = [row[7+i] for row in resting]
        filtered = [row[13+i] for row in resting]
        before, after = st.stdev(values), st.stdev(filtered)
        attenuation = f'{100*(1-after/before):.3f}' if before else 'no definida'
        print(f'{FIELDS[7+i]},{st.mean(values):.5f},{before:.5f},{after:.5f},{attenuation}')
    print('Errores I2C requieren revisar el monitor: el CSV contiene solo muestras válidas.')


if __name__ == '__main__':
    main()
