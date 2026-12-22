# 화면의 clockTick 은 정산을 먼저 하고 기준가를 나중에 움직인다. 소스의 해당 줄을 잘라 node 에서 돌려 확인한다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
lines = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8").split("\n")


def pick(*starts):
    return "\n".join(next(x for x in lines if x.startswith(s)) for s in starts)


i = next(k for k, x in enumerate(lines) if x.startswith("function clockTick"))
tick = "\n".join(lines[i:i + 4])
swapped = [lines[i], lines[i + 1], lines[i + 2], lines[i + 3]]
head = "function clockTick(){renderClock();"
settle_part = swapped[0][len(head):]
after = "\n".join([head + swapped[1], settle_part, swapped[2], swapped[3]])   # 기준가를 먼저 움직이는 대안
COMMON = "const S=1e6,state={mode:0,err:'sig'},clock={t:4*86400+15*3600},cashOrders=[];const none=()=>{};" \
         "const renderClock=none,renderInvest=none,renderCash=none,refreshDyn=none,bizOpen=()=>false,submitTx=none;\n" \
         + pick("function nextBiz9", "let rng=", "const nav=", "(()=>{let v=0.985", "function navStep", "const invReq=")
RUN = """
invReq.push({id:1,shares:50*S,state:'requested',cut:nextBiz9(clock.t),nav:0,cash:0,pay:0});
const before=nav.cur;clock.t=nextBiz9(clock.t);clockTick();const r=invReq[0];
console.log(JSON.stringify({before,used:r.nav,cash:r.cash,state:r.state,after:nav.cur,t:clock.t}))"""


def run(tick_src):
    p = subprocess.run(["node", "-"], input=(COMMON + "\n" + tick_src + RUN).encode("utf-8"), capture_output=True)
    if p.returncode:
        sys.exit(p.stderr.decode("utf-8", "replace")[-400:])
    return json.loads(p.stdout.decode("utf-8"))


for name, src in (("소스 그대로: 정산 -> 기준가 이동", tick), ("순서를 바꾼 대안: 기준가 이동 -> 정산", after)):
    d = run(src)
    print(name)
    print(f"  요청 때 기준가 {d['before'] / 1e6:.6f} | 정산에 쓴 기준가 {d['used'] / 1e6:.6f} | 정산 뒤 화면 기준가 {d['after'] / 1e6:.6f}")
    print(f"  상태 {d['state']} | 50 지분 -> {d['cash'] / 1e6:.6f} tUSD | 정산 기준가 = 요청 때 기준가: {d['before'] == d['used']}")
