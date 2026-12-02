"""Prueba de emparejamiento (bonding) del firmware SIDAM desde una PC con BlueZ.
fase: 'sin' (conectar sin emparejar), 'pair' (emparejar y probar), 'bonded' (reconectar ya emparejado)."""
import asyncio, sys, time
from bleak import BleakScanner, BleakClient
SVC="7a1d0001-8e10-4b7c-a321-19d8c0f2b601"; ST="7a1d0002-8e10-4b7c-a321-19d8c0f2b601"
CMD="7a1d0003-8e10-4b7c-a321-19d8c0f2b601"; DET="7a1d0004-8e10-4b7c-a321-19d8c0f2b601"
T0=time.time(); ev=[]
def log(*a): print(f"[{time.time()-T0:6.2f}]",*a,flush=True)
async def main(fase):
    d=await BleakScanner.find_device_by_filter(lambda d,ad: SVC in [u.lower() for u in ad.service_uuids], timeout=10)
    if not d: log("NO ENCONTRADO"); return
    log("encontrado",d.address,d.name)
    async with BleakClient(d, timeout=20) as c:
        if fase=='pair':
            ok=await c.pair(); log("pair():",ok)
        try: log("READ estado:",(await c.read_gatt_char(ST)).decode())
        except Exception as e: log("READ estado RECHAZADO:",e)
        if fase=='sin':
            try: await c.write_gatt_char(CMD,b"TEST",response=True); log("WRITE TEST aceptado (no deberia)")
            except Exception as e: log("WRITE RECHAZADO:",e)
            return
        def on(_,v): s=v.decode(); ev.append((time.time(),s)); log("NOTIFY",s)
        await c.start_notify(ST,on); await c.start_notify(DET,on); await asyncio.sleep(.5)
        t=time.time(); await c.write_gatt_char(CMD,b"TEST",response=True)
        await asyncio.sleep(1.5); log("TEST:", "OK" if any(x[1].startswith("TEST_EVENT") and x[0]>t for x in ev) else "FALLO")
        t=time.time(); await c.write_gatt_char(CMD,b"SIM",response=True); await asyncio.sleep(1.2)
        pre=[x for x in ev if ":PRE:" in x[1] and x[0]>t]
        if pre:
            await c.write_gatt_char(CMD,("CANCEL:"+pre[0][1].split(":")[1]).encode(),response=True); await asyncio.sleep(2.5)
            log("SIM/CANCEL:", "OK" if any(":WATCH:" in x[1] and x[0]>t for x in ev) else "FALLO")
asyncio.run(main(sys.argv[1]))
