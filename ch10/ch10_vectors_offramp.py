# 10장: 공유 시험 벡터의 현금화 장면을 파이썬과 자바스크립트 원장에서 각각 돌려 맞춰 본다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import SCALE, Clock, OffRamp, Token

V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))
DAY = "월화수목금토일"
label = lambda t: f"{t // 86400}일째 {DAY[t // 86400 % 7]}요일 {t % 86400 // 3600:02d}:{t % 3600 // 60:02d}"

# 1) 벡터에서 현금화 부분만 뽑는다
ops = V["ops"]
start = next(i for i, o in enumerate(ops) if o.get("call", {}).get("fn") == "offramp_request")
scene = [o for o in ops[start:] if o["op"] in ("setclock", "offproc")]
print("벡터의 현금화 장면")
for o in scene:
    print("  ", o["op"], label(o["t"]) if o["op"] == "setclock" else f"기대 {o['expect']}")

# 2) 파이썬 토이 원장
clock = Clock(V["clock0"])
usd = Token("tUSD", "admin")
usd.mint("admin", "bob", 100 * SCALE)
off = OffRamp(clock, usd)
off.request("bob", 40 * SCALE)
py = []
for o in scene:
    if o["op"] == "setclock":
        clock.t = o["t"]
    else:
        py.append(off.process())
print("파이썬   ", py, "창구 잔액", usd.balance_of("OFFRAMP") // SCALE, "상태", off.orders[1]["state"])

# 3) 자바스크립트 원장
js = """
const T = require(process.argv[1]), scene = JSON.parse(process.argv[2]);
const c = new T.Clock(0), u = new T.Token('tUSD', 'admin');
u.mint('admin', 'bob', 100n * T.SCALE);
const off = new T.OffRamp(c, u); off.request('bob', 40n * T.SCALE);
const got = [];
for (const o of scene) { if (o.op === 'setclock') c.t = o.t; else got.push(off.process()); }
console.log(JSON.stringify(got));
"""
r = subprocess.run(["node", "-e", js, str(ROOT / "app" / "ledger.js"), json.dumps(scene)],
                   capture_output=True, encoding="utf-8", check=True)
nd = json.loads(r.stdout)
want = [o["expect"] for o in scene if o["op"] == "offproc"]
print("자바스크립트", nd)
print("세 값이 같은가:", py == nd == want)

# 4) 블록 시각의 건너뜀
print()
B = V["expect"]["blocks"]
print("마지막 세 블록의 시각")
for a, b in zip(B[-4:], B[-3:]):
    print(f"  #{b['n']} {b['t']:,} ({label(b['t'])}) 앞 블록과 {b['t'] - a['t']:,}초")
