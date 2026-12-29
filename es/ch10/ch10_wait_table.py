# Cap. 10: medir en el libro de juguete cuántas horas espera el depósito bancario según la hora de la solicitud.
import os, sys
from pathlib import Path
from statistics import mean

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch10/out/.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
from toyledger import SCALE, Clock, OffRamp, Token

H, D = 3600, 86400
DAY = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


def wait(t0, step=H):
    """Presenta 40 tokens en t0, llama a process() cada step segundos y busca la primera vez que se procesa."""
    clock = Clock(t0)
    usd = Token("tUSD", "admin")
    usd.mint("admin", "bob", 100 * SCALE)
    off = OffRamp(clock, usd)
    off.request("bob", 40 * SCALE)
    while not off.process():
        clock.advance(step)
    return clock.t


def label(t):
    return f"{DAY[t // D % 7]} {t % D // H:02d}:{t % H // 60:02d}"


print("solicitud  procesado  espera")
for d, h in ((4, 15), (4, 16), (4, 17), (4, 21), (5, 10), (6, 23), (0, 8), (1, 18)):
    t0 = d * D + h * H
    t1 = wait(t0)
    print(f"{label(t0)}  {label(t1)}  {(t1 - t0) // H:3d} h")

print()
waits = [(wait(t * H) - t * H) // H for t in range(168)]
open_hours = sum(w == 0 for w in waits)
print(f"de las 168 horas de la semana, {open_hours} se procesan al momento ({open_hours / 168:.1%})")
print(f"espera promedio {mean(waits):.1f} h, la más larga {max(waits)} h (solicitud del {label(waits.index(max(waits)) * H)})")

print()
print("Espera promedio por día (las 24 horas de ese día)")
for d in range(7):
    w = waits[d * 24:(d + 1) * 24]
    print(f"  {DAY[d]}  {mean(w):5.1f} h  {'#' * round(mean(w))}")

print()
print("Justo antes y después del cierre (pasos de 1 segundo)")
for s in (17 * H - 1, 17 * H):
    t0 = 4 * D + s
    t1 = wait(t0, 1)
    print(f"  vie {s // H:02d}:{s % H // 60:02d}:{s % 60:02d} -> espera {(t1 - t0) / H:.2f} h")
