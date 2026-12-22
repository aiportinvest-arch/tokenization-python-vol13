# 표 위 카드의 '12개 중 1위 · 평균 34.35 대비'는
# 집계 기준이 다른 값을 한 평균으로 묶은 숫자다.
# 전체 평균과 기준별 평균을 나란히 계산한다.
import json, math, os, subprocess, sys
from collections import defaultdict
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch13/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return TYPES')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
T = json.loads(r.stdout)

# 화면 표의 칸은 소수 셋째 자리까지다
have = [(t["n"], round(t["v"], 3), t["basis"], t["asof"])
        for t in T if t["v"] is not None]
have.sort(key=lambda x: -x[1])
avg = sum(v for _, v, *_ in have) / len(have)
top = have[0]
print(f"값 있는 유형 {len(have)}개, 평균 {avg:.2f}")
print(f"{top[0]}: 1위, 평균 대비 {(top[1]/avg-1)*100:+.1f}%")
rest = [v for _, v, *_ in have[1:]]
print(f"1위를 뺀 평균 {sum(rest)/len(rest):.2f}")
print("평균보다 큰 유형:",
      [n for n, v, *_ in have if v > avg])

def color(b):       # types_ui.js 5줄의 색 갈래
    for k in ("분배", "TVL", "순자산", "시가"):
        if b.startswith(k):
            return k
    return "기타"

G = defaultdict(list)
for n, v, b, a in have:
    G[color(b)].append((n, v))
print("\n기준별로 나누면")
for k, xs in G.items():
    m = sum(v for _, v in xs) / len(xs)
    print(f"  {k}: {len(xs)}개, 평균 {m:.2f},"
          f" 맨 앞 {xs[0][0]}")
print("기준일 종류:", sorted({a for *_, a in have}))

# 막대 폭: 선형과 로그 (types_ui.js 17줄)
mx = have[0][1]
lin = lambda v: max(1.5, v / mx * 100)
log = lambda v: max(2, math.log10(v * 1000 + 1)
                    / math.log10(mx * 1000 + 1) * 100)
print("\n막대 폭(%)   선형   로그")
for n, v, *_ in (have[0], have[1], have[3], have[-1]):
    print(f"  {v:8.3f}  {lin(v):6.1f} {log(v):6.1f}  {n}")
small = [n for n, v, *_ in have if v / mx * 100 < 1.5]
print("선형에서 최소 폭 1.5%로 그려지는 유형:", len(small))
