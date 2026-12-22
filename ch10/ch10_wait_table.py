# 10장: 요청 시각마다 은행 입금까지 몇 시간을 기다리는지 토이 원장으로 잰다.
import os, sys
from pathlib import Path
from statistics import mean

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
from toyledger import SCALE, Clock, OffRamp, Token

H, D = 3600, 86400
DAY = "월화수목금토일"


def wait(t0, step=H):
    """t0 에 40 토큰을 내고, step 초마다 process() 를 불러 처음 처리된 시각을 찾는다."""
    clock = Clock(t0)
    usd = Token("tUSD", "admin")
    usd.mint("admin", "bob", 100 * SCALE)
    off = OffRamp(clock, usd)
    off.request("bob", 40 * SCALE)
    while not off.process():
        clock.advance(step)
    return clock.t


def label(t):
    return f"{DAY[t // D % 7]}요일 {t % D // H:02d}:{t % H // 60:02d}"


print("요청           처리           대기")
for d, h in ((4, 15), (4, 16), (4, 17), (4, 21), (5, 10), (6, 23), (0, 8), (1, 18)):
    t0 = d * D + h * H
    t1 = wait(t0)
    print(f"{label(t0)}  {label(t1)}  {(t1 - t0) // H:3d}시간")

print()
waits = [(wait(t * H) - t * H) // H for t in range(168)]
open_hours = sum(w == 0 for w in waits)
print(f"한 주 168시간 가운데 바로 처리되는 시각 {open_hours}개({open_hours / 168:.1%})")
print(f"평균 대기 {mean(waits):.1f}시간, 가장 긴 대기 {max(waits)}시간({label(waits.index(max(waits)) * H)} 요청)")

print()
print("요일별 평균 대기(그 요일의 24개 시각)")
for d in range(7):
    w = waits[d * 24:(d + 1) * 24]
    print(f"  {DAY[d]}  {mean(w):5.1f}시간  {'#' * round(mean(w))}")

print()
print("문 닫기 직전과 직후(1초 단위)")
for s in (17 * H - 1, 17 * H):
    t0 = 4 * D + s
    t1 = wait(t0, 1)
    print(f"  금요일 {s // H:02d}:{s % H // 60:02d}:{s % 60:02d} -> 대기 {(t1 - t0) / H:.2f}시간")
