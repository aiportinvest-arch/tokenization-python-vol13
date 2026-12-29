# ch01_two_ledgers.py - buscar qué archivo de libro usan las pantallas y comparar los relojes bancarios hora por hora en una semana
# Lee: AIPORT_ROOT/app/*.js, toy/toyledger.py  (usa node)
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch01/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
import toyledger as T  # noqa: E402

# 1) quién usa TokenLedger (el nombre de ledger.js) y quién llama las funciones del libro de la pantalla
order = re.search(r"APPJS = \[(.*?)\]", (ROOT / "build.py").read_text(encoding="utf-8")).group(1)
files = re.findall(r'"([\w.]+)"', order)
print("Nombres contados: A TokenLedger, B submitTx(, C produceBlock(, D verifyChain(")
print(f"{'file':<18}{'A':>4}{'B':>4}{'C':>4}{'D':>4}")
for f in files:
    src = (ROOT / "app" / f).read_text(encoding="utf-8")
    n = [len(re.findall(p, src)) for p in ("TokenLedger", r"submitTx\(", r"produceBlock\(", r"verifyChain\(")]
    if any(n):
        print(f"{f:<18}" + "".join(f"{x:>4}" for x in n))

# 2) tres relojes bancarios: comparar toyledger.py, ledger.js y token.js en 168 horas
JS = r"""
const fs=require('fs'),R=process.argv[1];
const L=require(R+'/app/ledger.js');
const src=fs.readFileSync(R+'/app/token.js','utf8');
const pick=s=>src.split('\n').find(x=>x.startsWith(s));
const api=new Function('clock',pick('const bizOpen=')+pick('function nextBiz9(')+'return {bizOpen,nextBiz9}');
const out=[];
for(let h=0;h<168;h++){const c={t:h*3600},a=api(c);
  out.push([new L.Clock(h*3600).businessOpen(),a.bizOpen(),a.nextBiz9(h*3600)]);}
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
js = json.loads(r.stdout)
py = [T.Clock(h * 3600).business_open() for h in range(168)]
print("\nHoras en que los tres relojes coinciden:", sum(p == a == b for p, (a, b, _) in zip(py, js)), "/ 168")
print("Horas con el banco abierto:", sum(py), f"/ 168 = {sum(py) / 168:.1%}")
wait = [0 if a else (n - h * 3600) / 3600 for h, (a, _, n) in enumerate(js)]
print(f"Retiro pedido a cada hora en punto: espera media {sum(wait) / 168:.1f} h, máxima {max(wait):.0f} h")
h = wait.index(max(wait))
print("Hora de pedido con la espera más larga:", ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")[h // 24], f"{h % 24:02d}:00")
print("Finalidad del libro:", 3 * 12, "s (tres bloques), a cualquier hora")
