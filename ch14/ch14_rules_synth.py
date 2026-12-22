# 합성 응답(가짜 값)으로 build_products.py 의 규칙을 돌린다.
# 응답에 없으면 칸을 만들지 않는다. 0 과 '없음'은 다르다.
def live_of(p, cg):
    live = {}
    c = cg.get(p.get("cg") or "")
    if c and c.get("usd") is not None:
        live["price"] = c["usd"]
        if c.get("usd_market_cap"):
            live["mcap"] = round(c["usd_market_cap"] / 1e6, 1)
    return live

def cell(live, k):          # types_ui.js pvCell 의 판정
    v = live.get(k)
    return "실시간 값 없음" if v is None else f"{v:,}"

def in_bar(live):           # prodBars 는 0보다 큰 값만
    v = live.get("mcap")
    return v is not None and v > 0

RESP = {
    "big": {"usd": 1.0, "usd_market_cap": 2.87e9},
    "tiny": {"usd": 0.001, "usd_market_cap": 21_000.0},
    "zero": {"usd": 0.001, "usd_market_cap": 0.0},
    "noprice": {"usd": None, "usd_market_cap": 5e6}}
ROWS = [("큰 상품", "big"), ("아주 작은 상품", "tiny"),
        ("시총 0으로 온 응답", "zero"),
        ("가격이 빈 응답", "noprice"),
        ("응답에 없는 식별자", "typo"), ("식별자 없음", "")]
print("상품 | 가격 | 시총($M) | 막대")
for name, i in ROWS:
    lv = live_of({"cg": i}, RESP)
    print(f"{name} | {cell(lv, 'price')} |"
          f" {cell(lv, 'mcap')} |"
          f" {'그림' if in_bar(lv) else '뺌'}")

# 반올림 전에 작은 값을 알아보게 바꾼 판정
def mcap_label(raw):
    if not raw:
        return "실시간 값 없음"
    m = raw / 1e6
    return "$0.1M 미만" if m < 0.05 else f"${m:,.1f}M"
print("\n고친 표기")
for name, i in ROWS[:3]:
    print(" ", name, "→",
          mcap_label(RESP[i]["usd_market_cap"]))
