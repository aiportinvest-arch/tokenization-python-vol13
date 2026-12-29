# La tarjeta sobre la tabla, 'Puesto 1 de 12 · frente al promedio 34.35',
# junta en un solo promedio valores con bases de conteo distintas.
# Calcular lado a lado el promedio general y el promedio por base.
import json, math, os, subprocess, sys
from collections import defaultdict
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos"
          " de salida en ch13/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return TYPES')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
T = json.loads(r.stdout)

# las celdas de la tabla en pantalla llegan a tres decimales
have = [(t["n"], round(t["v"], 3), t["basis"], t["asof"])
        for t in T if t["v"] is not None]
have.sort(key=lambda x: -x[1])
avg = sum(v for _, v, *_ in have) / len(have)
top = have[0]
print(f"tipos con valor: {len(have)}, promedio {avg:.2f}")
print(f"{top[0]}: puesto 1, frente al promedio {(top[1]/avg-1)*100:+.1f}%")
rest = [v for _, v, *_ in have[1:]]
print(f"promedio sin el puesto 1: {sum(rest)/len(rest):.2f}")
print("tipos sobre el promedio:",
      [n for n, v, *_ in have if v > avg])

def color(b):       # familias de color, línea 5 de types_ui.js
    for k in ("Distribución", "TVL", "Activos netos", "Capitalización"):
        if b.startswith(k):
            return k
    return "Otro"

G = defaultdict(list)
for n, v, b, a in have:
    G[color(b)].append((n, v))
print("\nSeparado por base")
for k, xs in G.items():
    m = sum(v for _, v in xs) / len(xs)
    print(f"  {k}: {len(xs)} tipo(s), promedio {m:.2f},"
          f" primero {xs[0][0]}")
print("fechas de referencia:", sorted({a for *_, a in have}))

# ancho de barras: lineal y logarítmico (línea 17 de types_ui.js)
mx = have[0][1]
lin = lambda v: max(1.5, v / mx * 100)
log = lambda v: max(2, math.log10(v * 1000 + 1)
                    / math.log10(mx * 1000 + 1) * 100)
print("\nancho (%)    lineal  log")
for n, v, *_ in (have[0], have[1], have[3], have[-1]):
    print(f"  {v:8.3f}  {lin(v):6.1f} {log(v):6.1f}  {n}")
small = [n for n, v, *_ in have if v / mx * 100 < 1.5]
print("tipos dibujados con el mínimo de 1.5% en escala lineal:", len(small))
