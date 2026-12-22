# 같은 거래 한 건을 파이썬 토이 원장과 ledger.js 에 넣고 블록마다 상태가 어떻게 바뀌는지 맞춰 본다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import Clock, Ledger, Token, Wallet, SCALE

START = 4 * 86400 + 15 * 3600          # 금요일 15:00


def python_side(finality):
    clock = Clock(START)
    led = Ledger(clock)
    led.FINALITY_BLOCKS = finality
    a, b = Wallet(), Wallet()
    for w in (a, b):
        led.register(w)
    usd = Token("tUSD", a.address)
    usd.mint(a.address, a.address, 100 * SCALE)
    tid = led.submit(a, usd, b.address, 10 * SCALE, "r1")
    out = [(clock.t - START, led.status(tid))]
    for _ in range(4):
        led.produce_block()
        out.append((clock.t - START, led.status(tid)))
    return out


JS = r"""
const L=require(process.argv[1]),c=require('crypto'),S=1000000n,T=+process.argv[2];
const sha=s=>c.createHash('sha256').update(s).digest('hex');const clk=new L.Clock(T),led=new L.Ledger(clk,+process.argv[3]);
const usd=new L.Token('tUSD','a');usd.mint('a','a',100n*S);led.execute('t1','transfer','r1',()=>usd.transfer('a','b',10n*S));
const o=[[clk.t-T,led.status('t1')]];for(let i=0;i<4;i++){led.produceBlock(sha);o.push([clk.t-T,led.status('t1')])}
console.log(JSON.stringify(o))"""


def node_side(finality):
    r = subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js"), str(START), str(finality)], capture_output=True, check=True)
    return [tuple(x) for x in json.loads(r.stdout)]


for fin, label in ((2, "공개 체인"), (1, "허가형 체인")):
    py, js = python_side(fin), node_side(fin)
    print(f"[{label}: 확정 기준 {fin}블록]")
    for i, (t, st) in enumerate(py):
        print(f"  블록 {i} 뒤 | 모의 {t:>2}초 | {st}")
    print("  ledger.js 와 같은가:", py == js)
