# 공유 시험 벡터(vectors.json)에서 실패로 끝난 거래를 찾고, 저장된 블록 해시를 다시 계산한 뒤 자바스크립트 시험을 돌린다.
import hashlib, json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))
E = V["expect"]
calls = {}
for o in V["ops"]:
    if o["op"] == "tx":
        calls.setdefault(o["txid"], o)

print("조작", len(V["ops"]), "| 거래", len(E["txs"]), "| 블록", len(E["blocks"]))
for tid, t in E["txs"].items():
    if t["error"]:
        c = calls[tid]
        print(f"실패: 요청 {c['req']} {c['kind']} | 블록 {t['block']} | {t['error']} | 호출 {c['call']['fn']}")
reqs = [o["req"] for o in V["ops"] if o["op"] == "tx"]
print("두 번 제출된 요청 ID:", sorted({r for r in reqs if reqs.count(r) > 1}), "-> 거래는", len(set(reqs)), "건만 남는다")

prev, ok = "0" * 64, 0
for b in E["blocks"]:
    h = hashlib.sha256(f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}".encode()).hexdigest()
    ok += h == b["hash"] and prev == b["prev"]
    prev = b["hash"]
failed_in_block = sum(1 for b in E["blocks"] for t in b["txs"] if E["txs"][t]["error"])
print(f"블록 해시 재계산 일치 {ok}/{len(E['blocks'])} | 블록에 들어 있는 실패 거래 {failed_in_block}건")
print("에스크로 상태:", E["escrow"], "| carol 의 tUSD:", int(E["balances"]["tUSD"][V["addr"]["carol"]]) / 1e6)

r = subprocess.run(["node", "test_vectors.js"], cwd=ROOT / "test", capture_output=True)
print("--- node test/test_vectors.js (종료 코드", str(r.returncode) + ")")
print(r.stdout.decode("utf-8").strip())
