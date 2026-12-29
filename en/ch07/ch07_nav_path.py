# Rebuilds in Python the pseudo-random generator and 30-day history of token.js to see where the screen's first price 0.9966 comes from.
import math, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch07/out/.")
    sys.exit(2)
src = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8")
seed, mul, inc = map(int, re.search(r"let s=(\d+);return\(\)=>\(s=\(s\*(\d+)\+(\d+)\)>>>0\)", src).groups())
v0, n, drift, width = re.search(r"let v=([\d.]+);for\(let i=0;i<(\d+);i\+\+\)\{v\*=1\+\(rng\(\)-([\d.]+)\)\*([\d.]+)", src).groups()
v, n, drift, width = float(v0), int(n), float(drift), float(width)
print("constants read from the source: seed", seed, "| start", v, "| days", n, "| drift", drift, "| width", width)

s, hist = seed, []
for _ in range(n):
    s = (s * mul + inc) % 2**32
    v *= 1 + (s / 2**32 - drift) * width
    hist.append(v)
S = 1_000_000
nav = math.floor(hist[-1] * S + 0.5)
print("last value", f"{hist[-1]:.8f}", "-> smallest-unit integer", nav, "-> screen display", f"{nav / S:.4f}")
print("30-day low %.4f / high %.4f" % (min(hist), max(hist)))
print("mean daily move (expected value of the formula)", f"{(0.5 - drift) * width * 100:.3f}%", "| largest daily rise", f"{(1 - drift) * width * 100:.2f}%")

print("\nshares for a 100 tUSD subscription")
amt = 100 * S
print("  divided by raw value", amt * S // nav, "->", f"{amt / nav:.4f}", "-> screen", f"{amt / nav:.2f}")
print("  divided by 0.9966   ", amt * S // 996_600, "->", f"{amt / 996_600:.4f}", "-> on screen it would be", f"{amt / 996_600:.2f}")
print("  difference", (amt * S // nav) - (amt * S // 996_600), "smallest units")
cash = 50 * S * nav // S
print("amount for redeeming 50 shares", cash, "->", f"{cash / S:.2f} tUSD")

print("\nrange of raw values that display as 0.9966, and the shares then")
for x in (996_550, 996_551, 996_600, 996_649):
    print(f"  raw {x} | display {x / S:.4f} | 100 tUSD -> {amt / x:.4f} ({amt / x:.2f})")
