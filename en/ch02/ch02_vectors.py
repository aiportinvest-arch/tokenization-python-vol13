# ch02_vectors.py - rebuild the block hashes of the shared test data (vectors.json) in Python and tamper with every block
# Reads: AIPORT_ROOT/vectors.json, test/test_vectors.js (run with node)
import copy
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the saved output files in ch02/out/.")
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
print(len(V["ops"]), "operations, including", ops["tx"], "transaction submissions and", ops["block"], "blocks")
print("start time", V["clock0"], "s, blocks to finality", V["finality"])
blocks, prev, same = X["blocks"], "0" * 64, 0
for b in blocks:
    h = digest(prev, b)
    same += h == b["hash"]
    prev = h
print(f"Blocks whose rebuilt hash matches: {same} / {len(blocks)}")
for n in (1, 2, 17):
    print(f"  #{n} {blocks[n - 1]['hash'][:16]}  tx {len(blocks[n - 1]['txs'])}")
print("empty blocks:", [b["n"] for b in blocks if not b["txs"]])
print(len(X["txs"]), "transactions, status:", dict(Counter(t["status"] for t in X["txs"].values())))
for i, t in X["txs"].items():
    if t["error"]:
        print(f"  failed {i[:8]}  block #{t['block']}  {t['error']}")

print("\nuntouched chain:", verify(blocks))
hits = 0
for i in range(len(blocks)):
    for field in ("txs", "t"):
        c = copy.deepcopy(blocks)
        c[i][field] = c[i]["txs"] + ["forged"] if field == "txs" else c[i]["t"] + 1
        hits += verify(c) == i + 1
print(f"Two kinds of tampering per block: that block number named {hits} / {2 * len(blocks)} times")

r = subprocess.run(["node", str(ROOT / "test" / "test_vectors.js")], capture_output=True, text=True, encoding="utf-8")
print("\n[node test_vectors.js] exit code", r.returncode)
print(__import__("re").sub(r"process \(.*\)", "process (waits outside business hours -> processed on a business day)", r.stdout.strip()))
