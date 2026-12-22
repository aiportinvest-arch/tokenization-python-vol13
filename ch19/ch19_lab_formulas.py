# 계산식 시험대의 식 다섯 개를 원래 코드로 부르고, 파이썬 식과 맞춘 뒤 자료 파일 값과 비교한다.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),R=process.argv[1];const rd=f=>fs.readFileSync(R+'/app/'+f,'utf8');
const LABF=eval('('+rd('dyn_more.js').match(/const LABF=(\{.*?\});/)[1]+')');
const P=eval('('+rd('panels_dyn.js').match(/const P=(\{share:\[174.*?\})\[dyn/)[1]+')');
const out={};for(const k in P){const [a,b]=P[k];const pts=[];for(let i=0;i<=40;i++){const x=a*0.5+a*i/40;pts.push(LABF[k](x,b))}
out[k]={a,b,y:LABF[k](a,b),pts}}process.stdout.write(JSON.stringify(out));
"""
js = json.loads(subprocess.run(["node", "-e", JS, ROOT.as_posix()], capture_output=True, check=True).stdout)
F = {"share": lambda a, b: a / b * 100, "chg": lambda a, b: (a / b - 1) * 100, "spr": lambda a, b: a - b,
     "peg": lambda a, b: (a - 1) * 100, "krw": lambda a, b: (a / b - 1) * 100}
NAME = {"share": "USDT 비중", "chg": "USDS 월간", "spr": "펀드-SOFR", "peg": "USDC 편차", "krw": "원화 차이"}
print("식 | 첫 칸, 둘째 칸 → 결과 | -50% ~ +50% | 파이썬과 차이")
for k, r in js.items():
    grid = [r["a"] * 0.5 + r["a"] * i / 40 for i in range(41)]
    gap = max(abs(F[k](x, r["b"]) - y) for x, y in zip(grid, r["pts"]))
    print(f"{NAME[k]} | {r['a']}, {r['b']} → {r['y']:.3f} | {r['pts'][0]:.3f} ~ {r['pts'][-1]:.3f} | {gap:.0e}")

it = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]
coin = {c["sym"]: c for c in it["stable.coins"]["v"]}
DATA = {"share": (coin["USDT"]["now"], it["stable.total_usd_b"]["v"]), "chg": (coin["USDS"]["now"], coin["USDS"]["month"]),
        "spr": (4.3, it["rates.sofr"]["v"][-1][1]), "peg": (coin["USDC"]["price"], 1),
        "krw": (it["kr.usdt_krw"]["v"], it["fx.usdkrw"]["v"])}
print("\n시험대의 기본값과 자료 파일(token.json) 값")
for k, (a, b) in DATA.items():
    same = (a, b) == (js[k]["a"], js[k]["b"])
    print(f"{NAME[k]} | 자료 {a:g}, {b:g} → {F[k](a, b):.3f} | 시험대 {js[k]['y']:.3f} | {'같음' if same else '다름'}")
total2 = it["stable.total_last5"]["v"][-1]
print(f"\nUSDT 비중을 다른 합계({total2[0]} 계열 끝 값 {total2[1]})로 나누면 {coin['USDT']['now'] / total2[1] * 100:.3f}%")
