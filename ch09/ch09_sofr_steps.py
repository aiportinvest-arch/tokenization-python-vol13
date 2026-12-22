# 9장: SOFR 90영업일의 하루 변화와 빠진 평일을 센다.
import datetime as dt
import json, os, sys
from pathlib import Path
from statistics import mean

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sofr = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))["sofr"]
rows = [(dt.date.fromisoformat(d), v) for d, v in sofr]

# 1) 하루 변화(bp)
step = [(b[0], round((b[1] - a[1]) * 100)) for a, b in zip(rows, rows[1:])]
big = max(step, key=lambda x: abs(x[1]))
rest = [abs(s) for d, s in step if d != big[0]]
print(f"하루 변화 {len(step)}개")
print(f"  가장 큰 하루: {big[0]} {big[1]:+d}bp")
print(f"  나머지 {len(rest)}개: 평균 크기 {mean(rest):.1f}bp, 최대 {max(rest)}bp")
total = round((rows[-1][1] - rows[0][1]) * 100)
print(f"  전체 변화 {total:+d}bp 가운데 그 하루가 {big[1]:+d}bp, 나머지 날 합 {total - big[1]:+d}bp")

# 2) 계단 앞뒤 평균
before = [v for d, v in rows if d < big[0]]
after = [v for d, v in rows if d >= big[0]]
print()
print("계단 앞뒤")
print(f"  앞 {len(before)}일 평균 {mean(before):.3f}%  범위 {min(before):.2f}~{max(before):.2f}")
print(f"  뒤 {len(after)}일 평균 {mean(after):.3f}%  범위 {min(after):.2f}~{max(after):.2f}")
print(f"  평균 차이 {(mean(after) - mean(before)) * 100:+.1f}bp")

# 3) 계열에 없는 평일
have = {d for d, _ in rows}
day, missing = rows[0][0], []
while day <= rows[-1][0]:
    if day.weekday() < 5 and day not in have:
        missing.append(day)
    day += dt.timedelta(days=1)
print()
print(f"달력 {(rows[-1][0] - rows[0][0]).days + 1}일, 평일 {len(rows) + len(missing)}일, 자료 {len(rows)}일")
print("  빠진 평일:", ", ".join(d.isoformat() for d in missing))

# 4) 화면의 막대 폭: |차이| x 40 (%), 100 에서 멈춘다
print()
print("차이 막대 폭")
for d in (0.02, 0.38, 1.00, 2.50, 4.00):
    print(f"  차이 {d:.2f}%p -> 막대 {min(100, abs(d) * 40):.1f}%")
