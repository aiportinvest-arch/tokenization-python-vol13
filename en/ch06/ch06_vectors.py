# Finds the failed transactions in the shared test vectors (vectors.json), recomputes the stored block hashes, then runs the JavaScript test.
import hashlib, json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch06/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))
E = V["expect"]
calls = {}
for o in V["ops"]:
    if o["op"] == "tx":
        calls.setdefault(o["txid"], o)

print("operations", len(V["ops"]), "| transactions", len(E["txs"]), "| blocks", len(E["blocks"]))
for tid, t in E["txs"].items():
    if t["error"]:
        c = calls[tid]
        print(f"failed: request {c['req']} {c['kind']} | block {t['block']} | {t['error']} | call {c['call']['fn']}")
reqs = [o["req"] for o in V["ops"] if o["op"] == "tx"]
print("request IDs submitted twice:", sorted({r for r in reqs if reqs.count(r) > 1}), "-> only", len(set(reqs)), "transactions remain")

prev, ok = "0" * 64, 0
for b in E["blocks"]:
    h = hashlib.sha256(f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}".encode()).hexdigest()
    ok += h == b["hash"] and prev == b["prev"]
    prev = b["hash"]
failed_in_block = sum(1 for b in E["blocks"] for t in b["txs"] if E["txs"][t]["error"])
print(f"recomputed block hashes match {ok}/{len(E['blocks'])} | failed transactions inside blocks {failed_in_block}")
print("escrow state:", E["escrow"], "| carol's tUSD:", int(E["balances"]["tUSD"][V["addr"]["carol"]]) / 1e6)

r = subprocess.run(["node", "test_vectors.js"], cwd=ROOT / "test", capture_output=True)
print("--- node test/test_vectors.js (exit code", str(r.returncode) + ")")
import re
# one test label from the site source is Korean; print it in English
print(re.sub(r"offramp process \(.*?\)", "off-ramp process (outside business hours: wait, then process on a business day)", r.stdout.decode("utf-8").strip()))
