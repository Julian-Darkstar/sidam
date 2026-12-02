"""Lee por BLE el resumen de salud del sensor (Q:...) que la placa SIDAM publica cada 5 s.
Requiere la laptop emparejada con la placa (bluetoothctl pair) y el Bluetooth del telefono apagado
(la placa acepta una sola conexion). Uso: python herramientas/salud_ble.py SEGUNDOS [ARCHIVO_CSV]"""
import asyncio, sys, time, csv
from bleak import BleakScanner, BleakClient
SVC = "7a1d0001-8e10-4b7c-a321-19d8c0f2b601"; DET = "7a1d0004-8e10-4b7c-a321-19d8c0f2b601"
T0 = time.time(); rows = []
async def main(dur, out):
    d = await BleakScanner.find_device_by_filter(lambda d, ad: SVC in [u.lower() for u in ad.service_uuids], timeout=15)
    if not d: print("Placa no encontrada (¿telefono conectado?)"); return
    async with BleakClient(d, timeout=20) as c:
        def on(_, v):
            s = v.decode(errors="replace"); t = time.time() - T0
            if s.startswith("Q:"):
                p = s.split(":"); rows.append([round(t, 1)] + p[1:])
                print(f"[{t:6.1f}s] perdidas={p[1]}%  reinicios={p[2]}  |a|={int(p[3])/1000:.3f} g  |giro|={p[4]} °/s", flush=True)
            else: print(f"[{t:6.1f}s] {s}", flush=True)
        await c.start_notify(DET, on)
        print("Conectado; esperando resúmenes cada 5 s…", flush=True)
        await asyncio.sleep(dur)
    if out:
        with open(out, "w", newline="") as f:
            w = csv.writer(f); w.writerow(["t_s", "perdidas_pct", "reinicios", "a_mg", "giro_dps"]); w.writerows(rows)
asyncio.run(main(float(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None))
