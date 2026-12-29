# Cap. 9: comprobar con node qué lee como número el parseFloat de la casilla de entrada.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "analysis2.js").read_text(encoding="utf-8")

# Se recortan dos expresiones del código de la pantalla y se usan tal cual.
parse = re.search(r"y=(parseFloat\(fundYield\[k\]\))", src).group(1)
calc = re.search(r"const dd=(isNaN\(y\)\?null:y-sofr);", src).group(1)
print("Expresiones recortadas:", parse, "/", calc)

inputs = ["4.3", " 4.3 ", "4.3%", "4,3", "aprox. 4.3", "", "-1", "430"]
js = f"""
const fundYield = {json.dumps(inputs)}, sofr = 3.92;
const out = fundYield.map((t, k) => {{ const y = {parse}; const dd = {calc};
  return dd === null ? 'Sin confirmar' : (dd >= 0 ? '+' : '') + dd.toFixed(2) + '%p'; }});
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", js], capture_output=True, encoding="utf-8", check=True)
shown = json.loads(r.stdout)
print()
print("Texto escrito  Diferencia en pantalla")
for t, s in zip(inputs, shown):
    print(f"  {t!r:<11} {s}")


def strict(text):
    """Alternativa más estricta: aceptar solo si todo el texto es un número entre 0 y 100."""
    t = text.strip().rstrip("%").strip()
    if not re.fullmatch(r"\d+(\.\d+)?", t) or not 0 <= float(t) <= 100:
        return None
    return float(t)


print()
print("Con lectura estricta")
for t in inputs:
    v = strict(t)
    print(f"  {t!r:<12} {'Sin confirmar' if v is None else f'{v - 3.92:+.2f}%p'}")
