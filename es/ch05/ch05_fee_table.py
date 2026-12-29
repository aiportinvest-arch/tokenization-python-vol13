# Lee tal cual la tabla de cadenas (CHS de analysis2.js), recalcula comisión y tiempo de finalidad y los coteja con las mismas constantes de panels_dyn.js.
import json, math, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch05/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
A2 = (ROOT / "app/analysis2.js").read_text(encoding="utf-8")
PD = (ROOT / "app/panels_dyn.js").read_text(encoding="utf-8")
chs_src = re.search(r"const CHS=(\[\[.*?\]\]);", A2).group(1)
JS = "const S=process.argv[1];const f=c=>eval(S);const o=[];" \
     "for(const g of [21000,65000,150000])for(const s of [0,1,2])o.push([g,s,f({gas:g,conf:2,stage:s})" \
     ".map(x=>[x[1],x[2],x[2]==null?null:(g*x[2]*1e-9).toExponential(2),x[3]])]);console.log(JSON.stringify(o))"
rows = json.loads(subprocess.run(["node", "-e", JS, chs_src], capture_output=True, check=True).stdout.decode("utf-8"))
# el código del sitio leído aquí trae los nombres de las cadenas en coreano; imprimirlos en español
for _r in rows:
    for _c, _n in zip(_r[2], ["Ethereum L1", "Base (L2)", "Arbitrum One", "Solana", "Stellar"]):
        _c[0] = _n

print("1) Comisión = gas x precio (gwei) x 1e-9 (ETH)")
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
print("   casillas que difieren de Python:", bad)

print("2) Tiempo de finalidad por etapa (segundos); en Ethereum, 2 bloques de confirmación")
for name_i in range(5):
    t = [table[name_i][3] for gas, stage, table in rows if gas == 65000]
    print(f"   {rows[0][2][name_i][0]:<13}", [("sin confirmar" if v is None else v) for v in t])

print("3) El tiempo de la última etapa en dos escalas (barra de 40 casillas)")
last = [(r[0], r[3]) for r in rows[5][2] if r[3] is not None]
mx = max(v for _, v in last)
for n, v in last:
    lin = max(1, round(v / mx * 40))
    log = max(1, round(math.log10(v / 0.1) / math.log10(mx / 0.1) * 40))
    print(f"   {n:<12}{v:>7}  lineal " + "#" * lin)
    print(f"   {'':<12}{'':>7}  log    " + "=" * log)

print("4) ¿Están las mismas constantes en los dos archivos?")
for key, name in [("eth", "Ethereum L1"), ("base", "Base (L2)"), ("arb", "Arbitrum One")]:
    a = re.search(r"\['" + key + r"','[^']*',([0-9.]+)", chs_src).group(1)
    b = re.search(key + r":\{n:'[^']*',gwei:([0-9.]+)", PD).group(1)
    print(f"   {name:<12} barra {a} | tarjeta {b} | {'iguales' if a == b else 'distintas'}")
print("   precio del gas Ethereum / Base =", round(0.087 / 0.005, 1), "veces")
