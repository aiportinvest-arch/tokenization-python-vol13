# 화면의 첫 기준가 0.9966 이 어디서 나왔는지, token.js 의 의사 난수와 30일 이력을 파이썬으로 다시 만들어 본다.
import math, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
src = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8")
seed, mul, inc = map(int, re.search(r"let s=(\d+);return\(\)=>\(s=\(s\*(\d+)\+(\d+)\)>>>0\)", src).groups())
v0, n, drift, width = re.search(r"let v=([\d.]+);for\(let i=0;i<(\d+);i\+\+\)\{v\*=1\+\(rng\(\)-([\d.]+)\)\*([\d.]+)", src).groups()
v, n, drift, width = float(v0), int(n), float(drift), float(width)
print("소스에서 읽은 상수: 씨앗", seed, "| 시작", v, "| 날수", n, "| 기울기", drift, "| 폭", width)

s, hist = seed, []
for _ in range(n):
    s = (s * mul + inc) % 2**32
    v *= 1 + (s / 2**32 - drift) * width
    hist.append(v)
S = 1_000_000
nav = math.floor(hist[-1] * S + 0.5)
print("마지막 값", f"{hist[-1]:.8f}", "-> 최소 단위 정수", nav, "-> 화면 표시", f"{nav / S:.4f}")
print("30일 최저 %.4f / 최고 %.4f" % (min(hist), max(hist)))
print("하루 평균 움직임(식의 기댓값)", f"{(0.5 - drift) * width * 100:.3f}%", "| 하루 최대 상승", f"{(1 - drift) * width * 100:.2f}%")

print("\n청약 100 tUSD 의 지분")
amt = 100 * S
print("  원값으로 나눔   ", amt * S // nav, "->", f"{amt / nav:.4f}", "-> 화면", f"{amt / nav:.2f}")
print("  0.9966 으로 나눔", amt * S // 996_600, "->", f"{amt / 996_600:.4f}", "-> 화면이라면", f"{amt / 996_600:.2f}")
print("  차이", (amt * S // nav) - (amt * S // 996_600), "최소 단위")
cash = 50 * S * nav // S
print("상환 50 지분의 금액", cash, "->", f"{cash / S:.2f} tUSD")

print("\n0.9966 으로 보이는 원값의 폭과 그때의 지분")
for x in (996_550, 996_551, 996_600, 996_649):
    print(f"  원값 {x} | 표시 {x / S:.4f} | 100 tUSD -> {amt / x:.4f} ({amt / x:.2f})")
