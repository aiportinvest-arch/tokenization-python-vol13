# Traslada la fórmula del límite de reembolso y la reproducción trimestral (pvqSim) y la compara con el original.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los"
          " archivos de salida en ch16/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
src = (APP / "dyn_more.js").read_text(encoding="utf-8")
FN = re.search(r"^function pvqSim\(\).*$", src, re.M).group(0)

def pvq(req, cap, n=8):
    q, out = 0.0, []
    for _ in range(n):
        dem = q + req
        pay = min(cap, dem)
        q = dem - pay
        out.append((pay, q))
    return out

def original(req, cap):
    js = (f"const anChips={{cap:'{cap}',req:'{req}'}};" + FN +
          "console.log(JSON.stringify("
          "pvqSim().out.map(o=>[o.pay,o.q])))")
    r = subprocess.run(["node", "-e", js], text=True,
                       capture_output=True, check=True)
    return [tuple(x) for x in json.loads(r.stdout)]

print("pide tope | 1er trim.: pagado, en cola | cola T8 | original")
for req, cap in ((7, 5), (3, 5), (10, 7), (12, 5), (5, 5)):
    ratio = 100 if req <= 0 else min(req, cap) / req * 100
    out = pvq(req, cap)
    ok = out == original(req, cap)
    print(f"{req:3d}% {cap}% | {ratio:4.0f}%"
          f" {max(0, req - cap):4.1f}%p |"
          f" {out[-1][1]:5.1f}% | {'igual' if ok else 'difiere'}")

print("\nSolicitud 7%, tope 5%: parte recibida de toda la cola")
q = 0
for i, (pay, left) in enumerate(pvq(7, 5), 1):
    dem = q + 7
    print(f" T{i} cola+solicitud nueva {dem:4.0f}%"
          f" → {pay / dem * 100:3.0f}%")
    q = left

# ¿Concuerdan entre sí las tres cifras del caso del 1er trimestre de 2026?
ask, wait = 13.0, 4.6
print(f"\nCaso: solicitado {ask}, en cola {wait}"
      f" → pagado {(ask - wait) / ask * 100:.0f}%"
      f" (texto en pantalla: cerca de 2/3)")
