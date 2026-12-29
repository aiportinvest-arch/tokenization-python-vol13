# Ejecutar las reglas de build_products.py con una respuesta sintética (valores inventados).
# Si no está en la respuesta no se crea la celda. 0 y 'no hay' son distintos.
def live_of(p, cg):
    live = {}
    c = cg.get(p.get("cg") or "")
    if c and c.get("usd") is not None:
        live["price"] = c["usd"]
        if c.get("usd_market_cap"):
            live["mcap"] = round(c["usd_market_cap"] / 1e6, 1)
    return live

def cell(live, k):          # la condición de pvCell en types_ui.js
    v = live.get(k)
    return "Sin valor en vivo" if v is None else f"{v:,}"

def in_bar(live):           # prodBars solo toma valores mayores que 0
    v = live.get("mcap")
    return v is not None and v > 0

RESP = {
    "big": {"usd": 1.0, "usd_market_cap": 2.87e9},
    "tiny": {"usd": 0.001, "usd_market_cap": 21_000.0},
    "zero": {"usd": 0.001, "usd_market_cap": 0.0},
    "noprice": {"usd": None, "usd_market_cap": 5e6}}
ROWS = [("producto grande", "big"), ("producto muy pequeño", "tiny"),
        ("respuesta con capitalización 0", "zero"),
        ("respuesta con precio vacío", "noprice"),
        ("identificador ausente en la respuesta", "typo"), ("sin identificador", "")]
print("producto | precio | cap.($M) | barra")
for name, i in ROWS:
    lv = live_of({"cg": i}, RESP)
    print(f"{name} | {cell(lv, 'price')} |"
          f" {cell(lv, 'mcap')} |"
          f" {'se dibuja' if in_bar(lv) else 'se omite'}")

# condición cambiada para reconocer valores pequeños antes de redondear
def mcap_label(raw):
    if not raw:
        return "Sin valor en vivo"
    m = raw / 1e6
    return "menos de $0.1M" if m < 0.05 else f"${m:,.1f}M"
print("\netiqueta corregida")
for name, i in ROWS[:3]:
    print(" ", name, "→",
          mcap_label(RESP[i]["usd_market_cap"]))
