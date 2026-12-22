# 환매 한도 식과 분기 재생(pvqSim)을 옮겨 원본과 맞춘다.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch16/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
src = (APP / "dyn_more.js").read_text(encoding="utf-8")
FN = re.search(r"^function pvqSim\(\).*$", src, re.M).group(0)

def pvq(req, cap, n=8):
    q, out = 0.0, []
    for _ in range(n):
        dem = q + req
        pay = min(cap, dem)
        q = dem - pay
        out.append((pay, q))
    return out

def original(req, cap):
    js = (f"const anChips={{cap:'{cap}',req:'{req}'}};" + FN +
          "console.log(JSON.stringify("
          "pvqSim().out.map(o=>[o.pay,o.q])))")
    r = subprocess.run(["node", "-e", js], text=True,
                       capture_output=True, check=True)
    return [tuple(x) for x in json.loads(r.stdout)]

print("요청 상한 | 첫 분기 지급 이월 | 8분기 대기 | 원본")
for req, cap in ((7, 5), (3, 5), (10, 7), (12, 5), (5, 5)):
    ratio = 100 if req <= 0 else min(req, cap) / req * 100
    out = pvq(req, cap)
    ok = out == original(req, cap)
    print(f"{req:3d}% {cap}% | {ratio:4.0f}%"
          f" {max(0, req - cap):4.1f}%p |"
          f" {out[-1][1]:5.1f}% | {'같음' if ok else '다름'}")

print("\n요청 7%·상한 5%: 줄 선 전체 가운데 받는 비율")
q = 0
for i, (pay, left) in enumerate(pvq(7, 5), 1):
    dem = q + 7
    print(f" {i}분기 대기+새 요청 {dem:4.0f}%"
          f" → {pay / dem * 100:3.0f}%")
    q = left

# 2026년 1분기 사례의 세 숫자가 서로 맞는가
ask, wait = 13.0, 4.6
print(f"\n사례: 요청 {ask}, 대기 {wait}"
      f" → 지급 {(ask - wait) / ask * 100:.0f}%"
      f" (화면 글자: 약 2/3)")
