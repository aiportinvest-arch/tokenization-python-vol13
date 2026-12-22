# ch03_token_rules.py - 같은 블록에 공개형(tUSD)과 허가형(tSEC) 송금을 함께 넣어 토큰마다 결과가 갈리는 것을 본다
# 읽는 자료: AIPORT_ROOT/toy/toyledger.py (이름과 금액은 가상)
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
import toyledger as T  # noqa: E402

S = T.SCALE
led = T.Ledger(T.Clock(4 * 86400 + 15 * 3600))
W = {n: T.Wallet() for n in ("alice", "bob", "carol")}
for w in W.values():
    led.register(w)
A = {n: w.address for n, w in W.items()}
usd, sec = T.Token("tUSD", "관리자"), T.PermissionedToken("tSEC", "관리자")
sec.add_trusted_issuer("관리자", "발급자1")
sec.register_claim("발급자1", A["alice"], "KYC")
sec.register_claim("발급자1", A["bob"], "KYC")
usd.mint("관리자", A["alice"], 100 * S)
sec.mint("관리자", A["alice"], 50 * S)


def block(title, jobs):
    ids = [(name, led.submit(W[frm], tok, A[to], amt * S, name)) for name, frm, tok, to, amt in jobs]
    led.produce_block()
    print(title)
    for name, i in ids:
        print(f"  {name}: {led.txs[i]['status']} {led.txs[i]['error'] or ''}".rstrip())


def balances():
    for tok in (usd, sec):
        print("  잔액", tok.symbol, {n: tok.balance_of(a) / S for n, a in A.items()})


block("[블록 1] 같은 사람에게 두 토큰을 보낸다", [
    ("tUSD 10 -> carol", "alice", usd, "carol", 10),
    ("tSEC 10 -> carol", "alice", sec, "carol", 10),
    ("tSEC 10 -> bob", "alice", sec, "bob", 10)])
balances()
try:
    sec.register_claim("발급자2", A["carol"], "KYC")
except T.LedgerError as e:
    print("목록에 없는 발급자가 증명을 붙이면:", e.code)

sec.trusted.discard("발급자1")  # 발급자 한 곳만 명단에서 뺀다
print("\n발급자1 을 뺀 뒤 자격:", [n for n, a in A.items() if sec.is_verified(a)] or "아무도 없음",
      "| 남은 증명 기록", sum(len(c) for c in sec.claims.values()), "건")
block("[블록 2] 발급자를 뺀 뒤", [
    ("tSEC 5 -> alice", "bob", sec, "alice", 5),
    ("tUSD 5 -> alice", "carol", usd, "alice", 5)])
balances()

print("\n검사 순서(여럿이 잘못됐을 때 먼저 걸리는 것)")
for label, frm, to, amt in (("금액 0, 자격 없음", "bob", "carol", 0), ("잔액 부족, 자격 없음", "bob", "carol", 999),
                            ("보내는 쪽 자격 없음", "bob", "carol", 1)):
    try:
        sec.transfer(A[frm], A[to], amt * S)
    except T.LedgerError as e:
        print(f"  {label} -> {e.code}")
