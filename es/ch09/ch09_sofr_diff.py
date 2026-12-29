# Cap. 9: reconstruir las cifras de la pantalla de rendimiento frente a tasa a partir de los archivos de datos.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
hist = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))
tok = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))
sofr = hist["sofr"]
days = [d for d, _ in sofr]
val = [v for _, v in sofr]


def card(i):
    """Las tres tarjetas de hxPaintSofr: valor actual, cambio desde el inicio, máximo y mínimo hasta el punto de reproducción."""
    seen = val[: i + 1]
    return val[i], val[i] - val[0], max(seen), min(seen)


def diff(text, i):
    """Texto de la casilla menos el SOFR del punto de reproducción. Vacío da None ('Sin confirmar' en pantalla)."""
    if text == "":
        return None
    return float(text) - val[i]


def show(d):
    return "Sin confirmar" if d is None else f"{d:+.2f}%p"


print(f"SOFR {len(sofr)} días hábiles: {days[0]} {val[0]:.2f}% -> {days[-1]} {val[-1]:.2f}%")
print()
print("Tarjetas según el punto de reproducción")
for i in (0, 4, len(val) - 31, len(val) - 1):
    now, ch, hi, lo = card(i)
    print(f"  {i + 1:2d}/{len(val)} {days[i]}  {now:.2f}%  vs inicio {ch:+.2f}  máx {hi:.2f} mín {lo:.2f}")

print()
print("La misma entrada, distinto punto de reproducción")
points = (4, len(val) - 31, len(val) - 1)
print("  entrada " + "  ".join(days[i] for i in points))
for text in ("4.3", "3.9", ""):
    cells = "  ".join(f"{show(diff(text, i)):>9}" for i in points)
    print(f"  {text or '(nada)':<6}{cells}")

print()
print("Al contar la diferencia de una entrada de 3.9 en los 90 días hábiles")
signs = [round(3.9 - v, 2) for v in val]
print(f"  positivas {sum(s > 0 for s in signs)} días, cero {sum(s == 0 for s in signs)} días, "
      f"negativas {sum(s < 0 for s in signs)} días")

print()
print("Cotejo del SOFR en los dos archivos de datos")
long = dict(sofr)
for d, v in tok["items"]["rates.sofr"]["v"]:
    print(f"  {d}: token.json {v:.2f}  history.json {long[d]:.2f}  {'igual' if long[d] == v else 'distinto'}")
print(f"  último día: token.json {tok['items']['rates.sofr']['as_of']}, history.json {days[-1]}")
