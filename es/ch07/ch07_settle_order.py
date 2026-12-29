# El clockTick de la pantalla liquida primero y mueve el precio después. Se recortan las líneas del código y se corren en node para confirmarlo.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch07/out/.")
    sys.exit(2)
lines = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8").split("\n")


def pick(*starts):
    return "\n".join(next(x for x in lines if x.startswith(s)) for s in starts)


i = next(k for k, x in enumerate(lines) if x.startswith("function clockTick"))
tick = "\n".join(lines[i:i + 4])
swapped = [lines[i], lines[i + 1], lines[i + 2], lines[i + 3]]
head = "function clockTick(){renderClock();"
settle_part = swapped[0][len(head):]
after = "\n".join([head + swapped[1], settle_part, swapped[2], swapped[3]])   # alternativa que mueve primero el precio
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


for name, src in (("código tal cual: liquidar -> mover precio", tick), ("orden cambiado: mover precio -> liquidar", after)):
    d = run(src)
    print(name)
    print(f"  precio al solicitar {d['before'] / 1e6:.6f} | precio usado al liquidar {d['used'] / 1e6:.6f} | precio en pantalla después {d['after'] / 1e6:.6f}")
    print(f"  estado {d['state']} | 50 participaciones -> {d['cash'] / 1e6:.6f} tUSD | precio de liquidación = precio al solicitar: {d['before'] == d['used']}")
