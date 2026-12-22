# ch02_vectors.py - 공유 시험 자료(vectors.json)의 블록 지문을 파이썬으로 다시 만들고, 블록마다 변조해 본다
# 읽는 자료: AIPORT_ROOT/vectors.json, test/test_vectors.js (node 로 실행)
import copy
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다.")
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
print("조작", len(V["ops"]), "개, 그 가운데 거래 제출", ops["tx"], "번, 블록", ops["block"], "번")
print("출발 시각", V["clock0"], "초, 확정 블록 수", V["finality"])
blocks, prev, same = X["blocks"], "0" * 64, 0
for b in blocks:
    h = digest(prev, b)
    same += h == b["hash"]
    prev = h
print(f"다시 만든 지문이 같은 블록: {same} / {len(blocks)}")
for n in (1, 2, 17):
    print(f"  #{n} {blocks[n - 1]['hash'][:16]}  거래 {len(blocks[n - 1]['txs'])}건")
print("빈 블록:", [b["n"] for b in blocks if not b["txs"]])
print("거래", len(X["txs"]), "건, 상태:", dict(Counter(t["status"] for t in X["txs"].values())))
for i, t in X["txs"].items():
    if t["error"]:
        print(f"  실패 {i[:8]}  블록 #{t['block']}  {t['error']}")

print("\n손대지 않은 사슬:", verify(blocks))
hits = 0
for i in range(len(blocks)):
    for field in ("txs", "t"):
        c = copy.deepcopy(blocks)
        c[i][field] = c[i]["txs"] + ["forged"] if field == "txs" else c[i]["t"] + 1
        hits += verify(c) == i + 1
print(f"블록마다 두 가지로 변조: {hits} / {2 * len(blocks)} 번 그 번호를 짚음")

r = subprocess.run(["node", str(ROOT / "test" / "test_vectors.js")], capture_output=True, text=True, encoding="utf-8")
print("\n[node test_vectors.js] 종료 코드", r.returncode)
print(r.stdout.strip())
