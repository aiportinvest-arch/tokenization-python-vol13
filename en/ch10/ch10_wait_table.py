# Ch 10: measure on the toy ledger how many hours each request time waits for the bank deposit.
import os, sys
from pathlib import Path
from statistics import mean

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch10/out/.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
from toyledger import SCALE, Clock, OffRamp, Token

H, D = 3600, 86400
DAY = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def wait(t0, step=H):
    """File 40 tokens at t0, call process() every step seconds and find the first time it is processed."""
    clock = Clock(t0)
    usd = Token("tUSD", "admin")
    usd.mint("admin", "bob", 100 * SCALE)
    off = OffRamp(clock, usd)
    off.request("bob", 40 * SCALE)
    while not off.process():
        clock.advance(step)
    return clock.t


def label(t):
    return f"{DAY[t // D % 7]} {t % D // H:02d}:{t % H // 60:02d}"


print("request    processed  wait")
for d, h in ((4, 15), (4, 16), (4, 17), (4, 21), (5, 10), (6, 23), (0, 8), (1, 18)):
    t0 = d * D + h * H
    t1 = wait(t0)
    print(f"{label(t0)}  {label(t1)}  {(t1 - t0) // H:3d} h")

print()
waits = [(wait(t * H) - t * H) // H for t in range(168)]
open_hours = sum(w == 0 for w in waits)
print(f"of the 168 hours of a week, {open_hours} are processed at once ({open_hours / 168:.1%})")
print(f"average wait {mean(waits):.1f} h, longest wait {max(waits)} h (request on {label(waits.index(max(waits)) * H)})")

print()
print("Average wait by weekday (the 24 hours of that day)")
for d in range(7):
    w = waits[d * 24:(d + 1) * 24]
    print(f"  {DAY[d]}  {mean(w):5.1f} h  {'#' * round(mean(w))}")

print()
print("Just before and after closing (1-second steps)")
for s in (17 * H - 1, 17 * H):
    t0 = 4 * D + s
    t1 = wait(t0, 1)
    print(f"  Fri {s // H:02d}:{s % H // 60:02d}:{s % 60:02d} -> wait {(t1 - t0) / H:.2f} h")
