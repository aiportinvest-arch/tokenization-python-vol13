# Reconstruye en Python el generador pseudoaleatorio y el historial de 30 días de token.js para ver de dónde sale el primer precio 0.9966 de la pantalla.
import math, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch07/out/.")
    sys.exit(2)
src = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8")
seed, mul, inc = map(int, re.search(r"let s=(\d+);return\(\)=>\(s=\(s\*(\d+)\+(\d+)\)>>>0\)", src).groups())
v0, n, drift, width = re.search(r"let v=([\d.]+);for\(let i=0;i<(\d+);i\+\+\)\{v\*=1\+\(rng\(\)-([\d.]+)\)\*([\d.]+)", src).groups()
v, n, drift, width = float(v0), int(n), float(drift), float(width)
print("constantes leídas del código: semilla", seed, "| inicio", v, "| días", n, "| deriva", drift, "| ancho", width)

s, hist = seed, []
for _ in range(n):
    s = (s * mul + inc) % 2**32
    v *= 1 + (s / 2**32 - drift) * width
    hist.append(v)
S = 1_000_000
nav = math.floor(hist[-1] * S + 0.5)
print("último valor", f"{hist[-1]:.8f}", "-> entero en unidades mínimas", nav, "-> en pantalla", f"{nav / S:.4f}")
print("mínimo %.4f / máximo %.4f en 30 días" % (min(hist), max(hist)))
print("movimiento diario medio (valor esperado de la fórmula)", f"{(0.5 - drift) * width * 100:.3f}%", "| mayor subida diaria", f"{(1 - drift) * width * 100:.2f}%")

print("\nparticipaciones por una suscripción de 100 tUSD")
amt = 100 * S
print("  dividido por el valor original", amt * S // nav, "->", f"{amt / nav:.4f}", "-> pantalla", f"{amt / nav:.2f}")
print("  dividido por 0.9966           ", amt * S // 996_600, "->", f"{amt / 996_600:.4f}", "-> en pantalla sería", f"{amt / 996_600:.2f}")
print("  diferencia", (amt * S // nav) - (amt * S // 996_600), "unidades mínimas")
cash = 50 * S * nav // S
print("monto del reembolso de 50 participaciones", cash, "->", f"{cash / S:.2f} tUSD")

print("\nrango de valores originales que se ven como 0.9966, y las participaciones entonces")
for x in (996_550, 996_551, 996_600, 996_649):
    print(f"  original {x} | en pantalla {x / S:.4f} | 100 tUSD -> {amt / x:.4f} ({amt / x:.2f})")
