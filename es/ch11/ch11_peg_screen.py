# Cap. 11: comprobar de dónde salen las cifras de la pantalla de revisión de la paridad, contra el código y el archivo de datos.
import json, math, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch11/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma
src = (APP / "token.js").read_text(encoding="utf-8")
item = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]


def peg(price):
    """LABF.peg: desviación respecto de un dólar (%)."""
    return (price - 1) * 100


# 1) la conclusión en una línea de la pantalla se calcula con una constante escrita en el código
const = float(re.search(r"\['USDC','Fijo en \$1',([\d.]+)", src).group(1))
print(f"constante del código USDC {const} -> desviación {peg(const):+.3f}%")
print("veces que aparece la constante:", src.count(str(const)))
print("líneas que sobrescriben AN.peg con el archivo de datos:", len(re.findall(r"AN\.peg\s*=", src)))

# 2) el archivo de datos tiene aparte un precio por moneda
print()
print("Precios y desviaciones del archivo de datos")
for c in item["stable.coins"]["v"]:
    print(f"  {c['sym']:<5} {c['price']:.5f} USD  {peg(c['price']):+.3f}%  oferta {c['now']:.2f}B")

# 3) control deslizante: dólares y wones de 100 tokens
fx = item["fx.usdkrw"]["v"]
print()
print(f"Control deslizante (tipo {fx:,.2f})")
for dev in (1.0, 0.0, -0.3, -1.5, -3.0, -5.0):
    usd = 100 * (1 + dev / 100)
    print(f"  {dev:+.1f}%  ${usd:.2f}  {math.floor(usd * fx + 0.5):,} KRW")

# 4) diferencia de precio en wones y desfase de publicación
kr = item["kr.usdt_krw"]["v"]
print()
print(f"local {kr:,.0f} / tipo {fx:,.2f} - 1 = {(kr / fx - 1) * 100:+.3f}%")
print(f"fecha del tipo {item['fx.usdkrw']['as_of']}, fecha del precio local {item['kr.usdt_krw']['as_of']}")
base = re.search(r"Date\.UTC\((\d+),(\d+),(\d+)\)-Date\.UTC\(y", src).groups()
print(f"la fecha final del cálculo del desfase está escrita en el código: {base[0]}-{int(base[1]) + 1:02d}-{base[2]}")
