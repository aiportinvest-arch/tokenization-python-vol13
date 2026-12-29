# Cap. 11: ver si la expresión que decide la palabra de estado y la tabla de tramos del dibujo coinciden en cada paso del control.
import json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch11/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma
tok = (APP / "token.js").read_text(encoding="utf-8")
ana = (APP / "analysis2.js").read_text(encoding="utf-8")

# Se recortan del código de la pantalla la expresión de estado y la tabla de tramos y se pasan a node
state = re.search(r"\$\{(Math\.abs\(dev\)<0\.3\?.*?Desviación grande</span>')\}", tok).group(1)
zones = re.search(r"const zones=(\[\[.*?\]\]);", ana).group(1)
js = f"""
const zones = {zones}, out = [];
for (let k = -50; k <= 10; k++) {{
  const dev = k / 10, text = ({state}).replace(/<[^>]+>/g, '');
  const hit = zones.filter(z => dev >= z[0] && dev <= z[1]).map(z => z[3]);
  out.push([dev, text, hit]);
}}
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", js], capture_output=True, encoding="utf-8", check=True)
rows = json.loads(r.stdout)

print(f"{len(rows)} pasos del control deslizante")
print("  por palabra de estado:", dict(Counter(t for _, t, _ in rows)))
one = [x for x in rows if len(x[2]) == 1]
edge = [x for x in rows if len(x[2]) > 1]
print(f"  pasos con un solo tramo: {len(one)}, de ellos con palabra distinta: "
      f"{sum(t != h[0] for _, t, h in one)}")
print("  Pasos que caen en el borde de dos tramos:")
for d, t, h in edge:
    print(f"    {d:+.1f}%  palabra '{t}'  dibujo {' | '.join(h)}")

# la casilla de 'precio supuesto' de la misma pantalla tiene otros bordes
rep = (APP / "dyn_rep.js").read_text(encoding="utf-8")
label = re.search(r"\$\{(Math\.abs\(dev\)<0\.5\?.*?Fuera del ancla</span>'\))\}", rep).group(1)
js2 = f"""
const f = dev => ({state}).replace(/<[^>]+>/g, '');
const g = dev => ({label}).replace(/<[^>]+>/g, '');
const prices = [1, 0.997, 0.996, 0.995, 0.985, 0.982, 0.98, 0.95, 0.9];
console.log(JSON.stringify(prices.map(p => [p, f((p - 1) * 100), g((p - 1) * 100)])));
"""
r = subprocess.run(["node", "-e", js2], capture_output=True, encoding="utf-8", check=True)
print()
print("El mismo precio, dos etiquetas (control de desviación / casilla de precio supuesto)")
for p, a, b in json.loads(r.stdout):
    print(f"  {p:.3f} USD {(p - 1) * 100:+6.1f}%  {a} / {b}")
