# 9장: 수익률 대 금리 화면의 숫자를 자료 파일에서 다시 만든다.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
hist = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))
tok = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))
sofr = hist["sofr"]
days = [d for d, _ in sofr]
val = [v for _, v in sofr]


def card(i):
    """hxPaintSofr 의 카드 세 장: 지금 값, 시작 대비, 재생 시점까지의 최고·최저."""
    seen = val[: i + 1]
    return val[i], val[i] - val[0], max(seen), min(seen)


def diff(text, i):
    """입력 칸 글자 - 재생 시점 SOFR. 빈칸이면 None(화면의 '미확인')."""
    if text == "":
        return None
    return float(text) - val[i]


def show(d):
    return "미확인" if d is None else f"{d:+.2f}%p"


print(f"SOFR {len(sofr)}영업일: {days[0]} {val[0]:.2f}% -> {days[-1]} {val[-1]:.2f}%")
print()
print("재생 시점별 카드")
for i in (0, 4, len(val) - 31, len(val) - 1):
    now, ch, hi, lo = card(i)
    print(f"  {i + 1:2d}/{len(val)} {days[i]}  {now:.2f}%  시작 대비 {ch:+.2f}  최고 {hi:.2f} 최저 {lo:.2f}")

print()
print("같은 입력, 다른 재생 시점")
points = (4, len(val) - 31, len(val) - 1)
print("  입력    " + "  ".join(days[i] for i in points))
for text in ("4.3", "3.9", ""):
    cells = "  ".join(f"{show(diff(text, i)):>9}" for i in points)
    print(f"  {text or '(없음)':<6}{cells}")

print()
print("입력 3.9의 차이를 90영업일 모두에 대해 세면")
signs = [round(3.9 - v, 2) for v in val]
print(f"  플러스 {sum(s > 0 for s in signs)}일, 0은 {sum(s == 0 for s in signs)}일, "
      f"마이너스 {sum(s < 0 for s in signs)}일")

print()
print("두 자료 파일의 SOFR 대조")
long = dict(sofr)
for d, v in tok["items"]["rates.sofr"]["v"]:
    print(f"  {d}: token.json {v:.2f}  history.json {long[d]:.2f}  {'같음' if long[d] == v else '다름'}")
print(f"  마지막 날: token.json {tok['items']['rates.sofr']['as_of']}, history.json {days[-1]}")
