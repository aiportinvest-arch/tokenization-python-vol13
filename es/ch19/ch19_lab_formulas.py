# Llama las cinco fórmulas del banco desde el código original, las coteja en Python y con el archivo de datos.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch19/out/.")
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
NAME = {"share": "Proporción USDT", "chg": "USDS mensual", "spr": "Fondo-SOFR", "peg": "Desviación USDC", "krw": "Diferencia KRW"}
print("fórmula | casilla 1, 2 → resultado | -50% a +50% | diferencia con Python")
for k, r in js.items():
    grid = [r["a"] * 0.5 + r["a"] * i / 40 for i in range(41)]
    gap = max(abs(F[k](x, r["b"]) - y) for x, y in zip(grid, r["pts"]))
    print(f"{NAME[k]} | {r['a']}, {r['b']} → {r['y']:.3f} | {r['pts'][0]:.3f} ~ {r['pts'][-1]:.3f} | {gap:.0e}")

it = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]
coin = {c["sym"]: c for c in it["stable.coins"]["v"]}
DATA = {"share": (coin["USDT"]["now"], it["stable.total_usd_b"]["v"]), "chg": (coin["USDS"]["now"], coin["USDS"]["month"]),
        "spr": (4.3, it["rates.sofr"]["v"][-1][1]), "peg": (coin["USDC"]["price"], 1),
        "krw": (it["kr.usdt_krw"]["v"], it["fx.usdkrw"]["v"])}
print("\nValores iniciales del banco y del archivo de datos (token.json)")
for k, (a, b) in DATA.items():
    same = (a, b) == (js[k]["a"], js[k]["b"])
    print(f"{NAME[k]} | datos {a:g}, {b:g} → {F[k](a, b):.3f} | banco {js[k]['y']:.3f} | {'igual' if same else 'distinto'}")
total2 = it["stable.total_last5"]["v"][-1]
print(f"\nProporción USDT con otro total (último valor de la serie, {total2[0]}: {total2[1]}): {coin['USDT']['now'] / total2[1] * 100:.3f}%")
