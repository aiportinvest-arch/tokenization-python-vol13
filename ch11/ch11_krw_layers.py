# 11장: 국내 USDT 가격과 환율의 차이를 두 겹(달러 이탈, 국내 웃돈)으로 나눈다.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
item = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]
fx = item["fx.usdkrw"]["v"]
kr = item["kr.usdt_krw"]["v"]
px = next(c["price"] for c in item["stable.coins"]["v"] if c["sym"] == "USDT")

gap = kr / fx - 1                 # 화면이 보여 주는 값
dollar = px - 1                   # 달러 시장에서의 1달러 이탈
local = kr / (fx * px) - 1        # 달러 이탈을 걷어 낸 국내 웃돈
print(f"USDT {px}달러, 환율 {fx:,.2f}, 국내가 {kr:,.0f}원")
print(f"  화면의 차이    {gap:+.3%}")
print(f"  달러 이탈      {dollar:+.3%}")
print(f"  국내 웃돈      {local:+.3%}")
print(f"  곱해서 되돌리기 {(1 + dollar) * (1 + local) - 1:+.3%}")

print()
print("환율이 고시 뒤 움직였다고 가정하면(국내가 고정)")
for move in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5):
    f = fx * (1 + move / 100)
    print(f"  환율 {move:+.1f}% ({f:,.2f}) -> 차이 {kr / f - 1:+.2%}")
print(f"  차이가 0이 되는 환율 {kr:,.2f}원, 고시값보다 {kr / fx - 1:+.2%}")

print()
print("1달러 이탈이 -5%일 때 국내 웃돈이 그대로라면")
print(f"  국내 이론가 {fx * 0.95 * (1 + local):,.0f}원, 환율 대비 {0.95 * (1 + local) - 1:+.2%}")
