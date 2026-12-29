# Run the rules of build_products.py on a synthetic response (made-up values).
# Not in the response: no cell is created. 0 and 'none' are different.
def live_of(p, cg):
    live = {}
    c = cg.get(p.get("cg") or "")
    if c and c.get("usd") is not None:
        live["price"] = c["usd"]
        if c.get("usd_market_cap"):
            live["mcap"] = round(c["usd_market_cap"] / 1e6, 1)
    return live

def cell(live, k):          # the test used by pvCell in types_ui.js
    v = live.get(k)
    return "No live value" if v is None else f"{v:,}"

def in_bar(live):           # prodBars takes only values above 0
    v = live.get("mcap")
    return v is not None and v > 0

RESP = {
    "big": {"usd": 1.0, "usd_market_cap": 2.87e9},
    "tiny": {"usd": 0.001, "usd_market_cap": 21_000.0},
    "zero": {"usd": 0.001, "usd_market_cap": 0.0},
    "noprice": {"usd": None, "usd_market_cap": 5e6}}
ROWS = [("big product", "big"), ("tiny product", "tiny"),
        ("response with market cap 0", "zero"),
        ("response with empty price", "noprice"),
        ("id not in the response", "typo"), ("no id", "")]
print("product | price | mcap($M) | bar")
for name, i in ROWS:
    lv = live_of({"cg": i}, RESP)
    print(f"{name} | {cell(lv, 'price')} |"
          f" {cell(lv, 'mcap')} |"
          f" {'drawn' if in_bar(lv) else 'left out'}")

# a test changed to recognize small values before rounding
def mcap_label(raw):
    if not raw:
        return "No live value"
    m = raw / 1e6
    return "under $0.1M" if m < 0.05 else f"${m:,.1f}M"
print("\ncorrected label")
for name, i in ROWS[:3]:
    print(" ", name, "→",
          mcap_label(RESP[i]["usd_market_cap"]))
