# 체인 표(analysis2.js 의 CHS)를 그대로 읽어 수수료·확정 시간을 다시 계산하고 panels_dyn.js 의 같은 상수와 맞춰 본다.
import json, math, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
A2 = (ROOT / "app/analysis2.js").read_text(encoding="utf-8")
PD = (ROOT / "app/panels_dyn.js").read_text(encoding="utf-8")
chs_src = re.search(r"const CHS=(\[\[.*?\]\]);", A2).group(1)
JS = "const S=process.argv[1];const f=c=>eval(S);const o=[];" \
     "for(const g of [21000,65000,150000])for(const s of [0,1,2])o.push([g,s,f({gas:g,conf:2,stage:s})" \
     ".map(x=>[x[1],x[2],x[2]==null?null:(g*x[2]*1e-9).toExponential(2),x[3]])]);console.log(JSON.stringify(o))"
rows = json.loads(subprocess.run(["node", "-e", JS, chs_src], capture_output=True, check=True).stdout.decode("utf-8"))

print("1) 수수료 = 가스 x 단가(gwei) x 1e-9 (ETH)")
bad = 0
for gas, stage, table in rows:
    if stage != 0:
        continue
    cells = []
    for name, gwei, js_fee, _ in table:
        if gwei is None:
            continue
        py = gas * gwei * 1e-9
        mant, ex = f"{py:.2e}".split("e")
        same = f"{mant}e{int(ex)}" == js_fee
        bad += not same
        cells.append(f"{name} {js_fee}")
    print(f"   {gas:>7,}  " + " | ".join(cells))
print("   파이썬과 다른 칸:", bad)

print("2) 단계별 확정 시간(초), 이더리움은 확인 2블록")
for name_i in range(5):
    t = [table[name_i][3] for gas, stage, table in rows if gas == 65000]
    print(f"   {rows[0][2][name_i][0]:<13}", [("미확인" if v is None else v) for v in t])

print("3) 마지막 단계의 시간을 두 눈금으로 (막대 40칸)")
last = [(r[0], r[3]) for r in rows[5][2] if r[3] is not None]
mx = max(v for _, v in last)
for n, v in last:
    lin = max(1, round(v / mx * 40))
    log = max(1, round(math.log10(v / 0.1) / math.log10(mx / 0.1) * 40))
    print(f"   {n:<12}{v:>7}  선형 " + "#" * lin)
    print(f"   {'':<12}{'':>7}  로그 " + "=" * log)

print("4) 같은 상수가 두 파일에 있는가")
for key, name in [("eth", "이더리움 L1"), ("base", "Base (L2)"), ("arb", "Arbitrum One")]:
    a = re.search(r"\['" + key + r"','[^']*',([0-9.]+)", chs_src).group(1)
    b = re.search(key + r":\{n:'[^']*',gwei:([0-9.]+)", PD).group(1)
    print(f"   {name:<12} 막대 {a} | 카드 {b} | {'같다' if a == b else '다르다'}")
print("   이더리움 / Base 단가 =", round(0.087 / 0.005, 1), "배")
