# Cap. 9: contar los cambios diarios de 90 días hábiles de SOFR y los días entre semana que faltan.
import datetime as dt
import json, os, sys
from pathlib import Path
from statistics import mean

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sofr = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))["sofr"]
rows = [(dt.date.fromisoformat(d), v) for d, v in sofr]

# 1) cambio diario (pb)
step = [(b[0], round((b[1] - a[1]) * 100)) for a, b in zip(rows, rows[1:])]
big = max(step, key=lambda x: abs(x[1]))
rest = [abs(s) for d, s in step if d != big[0]]
print(f"{len(step)} cambios diarios")
print(f"  el mayor de un día: {big[0]} {big[1]:+d}pb")
print(f"  los otros {len(rest)}: tamaño promedio {mean(rest):.1f}pb, máximo {max(rest)}pb")
total = round((rows[-1][1] - rows[0][1]) * 100)
print(f"  del cambio total de {total:+d}pb, ese día aporta {big[1]:+d}pb y los demás suman {total - big[1]:+d}pb")

# 2) promedios antes y después del escalón
before = [v for d, v in rows if d < big[0]]
after = [v for d, v in rows if d >= big[0]]
print()
print("Antes y después del escalón")
print(f"  {len(before)} días antes: promedio {mean(before):.3f}%  rango {min(before):.2f}~{max(before):.2f}")
print(f"  {len(after)} días después: promedio {mean(after):.3f}%  rango {min(after):.2f}~{max(after):.2f}")
print(f"  diferencia de promedios {(mean(after) - mean(before)) * 100:+.1f}pb")

# 3) días entre semana que no están en la serie
have = {d for d, _ in rows}
day, missing = rows[0][0], []
while day <= rows[-1][0]:
    if day.weekday() < 5 and day not in have:
        missing.append(day)
    day += dt.timedelta(days=1)
print()
print(f"calendario {(rows[-1][0] - rows[0][0]).days + 1} días, entre semana {len(rows) + len(missing)}, datos {len(rows)}")
print("  días entre semana ausentes:", ", ".join(d.isoformat() for d in missing))

# 4) ancho de la barra en pantalla: |diferencia| x 40 (%), con tope de 100
print()
print("Ancho de la barra de diferencia")
for d in (0.02, 0.38, 1.00, 2.50, 4.00):
    print(f"  diferencia {d:.2f}%p -> barra {min(100, abs(d) * 40):.1f}%")
