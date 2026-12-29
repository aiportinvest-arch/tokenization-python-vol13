# ch02_vectors.py - rehacer en Python los hashes de bloque de los datos de prueba compartidos (vectors.json) y alterar cada bloque
# Lee: AIPORT_ROOT/vectors.json, test/test_vectors.js (se ejecuta con node)
import copy
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch02/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))
X = V["expect"]


def digest(prev, b):
    s = f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}"
    return hashlib.sha256(s.encode()).hexdigest()


def verify(blocks):
    prev = "0" * 64
    for b in blocks:
        if b["prev"] != prev or b["hash"] != digest(prev, b):
            return b["n"]
        prev = b["hash"]
    return 0


ops = Counter(o["op"] for o in V["ops"])
print(len(V["ops"]), "operaciones, de ellas", ops["tx"], "envíos de transacción y", ops["block"], "bloques")
print("hora de partida", V["clock0"], "s, bloques para la finalidad", V["finality"])
blocks, prev, same = X["blocks"], "0" * 64, 0
for b in blocks:
    h = digest(prev, b)
    same += h == b["hash"]
    prev = h
print(f"Bloques cuyo hash rehecho coincide: {same} / {len(blocks)}")
for n in (1, 2, 17):
    print(f"  #{n} {blocks[n - 1]['hash'][:16]}  tx {len(blocks[n - 1]['txs'])}")
print("bloques vacíos:", [b["n"] for b in blocks if not b["txs"]])
print(len(X["txs"]), "transacciones, estado:", dict(Counter(t["status"] for t in X["txs"].values())))
for i, t in X["txs"].items():
    if t["error"]:
        print(f"  fallida {i[:8]}  bloque #{t['block']}  {t['error']}")

print("\ncadena sin tocar:", verify(blocks))
hits = 0
for i in range(len(blocks)):
    for field in ("txs", "t"):
        c = copy.deepcopy(blocks)
        c[i][field] = c[i]["txs"] + ["forged"] if field == "txs" else c[i]["t"] + 1
        hits += verify(c) == i + 1
print(f"Dos alteraciones por bloque: señaló su número {hits} / {2 * len(blocks)} veces")

r = subprocess.run(["node", str(ROOT / "test" / "test_vectors.js")], capture_output=True, text=True, encoding="utf-8")
print("\n[node test_vectors.js] código de salida", r.returncode)
print(__import__("re").sub(r"process \(.*\)", "process (espera fuera del horario bancario -> se procesa en día hábil)", r.stdout.strip()))
