# 11장: 페그 점검 화면의 숫자가 어디서 오는지 코드와 자료 파일을 맞춰 본다.
import json, math, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "token.js").read_text(encoding="utf-8")
item = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]


def peg(price):
    """LABF.peg: 1달러 대비 편차(%)."""
    return (price - 1) * 100


# 1) 화면의 한 줄 결론은 코드 안의 상수로 계산한다
const = float(re.search(r"\['USDC','1달러 고정형',([\d.]+)", src).group(1))
print(f"코드 상수 USDC {const} -> 편차 {peg(const):+.3f}%")
print("상수가 나오는 횟수:", src.count(str(const)))
print("자료 파일로 AN.peg 를 덮어쓰는 줄:", len(re.findall(r"AN\.peg\s*=", src)))

# 2) 자료 파일에는 코인별 가격이 따로 있다
print()
print("자료 파일의 가격과 편차")
for c in item["stable.coins"]["v"]:
    print(f"  {c['sym']:<5} {c['price']:.5f}달러  {peg(c['price']):+.3f}%  공급 {c['now']:.2f}B")

# 3) 슬라이더: 100토큰의 달러와 원화
fx = item["fx.usdkrw"]["v"]
print()
print(f"슬라이더(환율 {fx:,.2f})")
for dev in (1.0, 0.0, -0.3, -1.5, -3.0, -5.0):
    usd = 100 * (1 + dev / 100)
    print(f"  {dev:+.1f}%  ${usd:.2f}  {math.floor(usd * fx + 0.5):,}원")

# 4) 원화 가격 차이와 고시 시차
kr = item["kr.usdt_krw"]["v"]
print()
print(f"국내가 {kr:,.0f} / 환율 {fx:,.2f} - 1 = {(kr / fx - 1) * 100:+.3f}%")
print(f"환율 기준일 {item['fx.usdkrw']['as_of']}, 국내가 기준일 {item['kr.usdt_krw']['as_of']}")
base = re.search(r"Date\.UTC\((\d+),(\d+),(\d+)\)-Date\.UTC\(y", src).groups()
print(f"시차 계산의 끝 날짜는 코드에 적힌 {base[0]}-{int(base[1]) + 1:02d}-{base[2]}")
