# Busca en los vectores de prueba compartidos (vectors.json) las transacciones fallidas, recalcula los hashes de bloque guardados y corre la prueba en JavaScript.
import hashlib, json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch06/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))
E = V["expect"]
calls = {}
for o in V["ops"]:
    if o["op"] == "tx":
        calls.setdefault(o["txid"], o)

print("operaciones", len(V["ops"]), "| transacciones", len(E["txs"]), "| bloques", len(E["blocks"]))
for tid, t in E["txs"].items():
    if t["error"]:
        c = calls[tid]
        print(f"fallida: solicitud {c['req']} {c['kind']} | bloque {t['block']} | {t['error']} | llamada {c['call']['fn']}")
reqs = [o["req"] for o in V["ops"] if o["op"] == "tx"]
print("IDs de solicitud enviados dos veces:", sorted({r for r in reqs if reqs.count(r) > 1}), "-> quedan solo", len(set(reqs)), "transacciones")

prev, ok = "0" * 64, 0
for b in E["blocks"]:
    h = hashlib.sha256(f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}".encode()).hexdigest()
    ok += h == b["hash"] and prev == b["prev"]
    prev = b["hash"]
failed_in_block = sum(1 for b in E["blocks"] for t in b["txs"] if E["txs"][t]["error"])
print(f"hashes de bloque recalculados que coinciden {ok}/{len(E['blocks'])} | transacciones fallidas dentro de bloques {failed_in_block}")
print("estado del escrow:", E["escrow"], "| tUSD de carol:", int(E["balances"]["tUSD"][V["addr"]["carol"]]) / 1e6)

r = subprocess.run(["node", "test_vectors.js"], cwd=ROOT / "test", capture_output=True)
print("--- node test/test_vectors.js (código de salida", str(r.returncode) + ")")
import re
# una etiqueta de prueba del código del sitio está en coreano; imprimirla en español
print(re.sub(r"offramp process \(.*?\)", "proceso de retiro (fuera de horario: esperar y procesar en día hábil)", r.stdout.decode("utf-8").strip()))
