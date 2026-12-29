# Cap. 11: separar en dos capas (desviación en dólares y prima local) la diferencia entre el precio local de USDT y el tipo de cambio.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch11/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma
item = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]
fx = item["fx.usdkrw"]["v"]
kr = item["kr.usdt_krw"]["v"]
px = next(c["price"] for c in item["stable.coins"]["v"] if c["sym"] == "USDT")

gap = kr / fx - 1                 # el valor que muestra la pantalla
dollar = px - 1                   # desviación respecto de un dólar en el mercado en dólares
local = kr / (fx * px) - 1        # prima local una vez quitada la desviación en dólares
print(f"USDT {px} USD, tipo {fx:,.2f}, precio local {kr:,.0f} KRW")
print(f"  diferencia en pantalla {gap:+.3%}")
print(f"  desviación en dólares  {dollar:+.3%}")
print(f"  prima local            {local:+.3%}")
print(f"  multiplicando de vuelta {(1 + dollar) * (1 + local) - 1:+.3%}")

print()
print("Si el tipo se hubiera movido tras la publicación (precio local fijo)")
for move in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5):
    f = fx * (1 + move / 100)
    print(f"  tipo {move:+.1f}% ({f:,.2f}) -> diferencia {kr / f - 1:+.2%}")
print(f"  tipo con diferencia 0: {kr:,.2f} KRW, {kr / fx - 1:+.2%} respecto del publicado")

print()
print("Si la desviación en dólares es de -5% y la prima local se mantiene")
print(f"  precio local teórico {fx * 0.95 * (1 + local):,.0f} KRW, {0.95 * (1 + local) - 1:+.2%} frente al tipo")
