# ch03_token_rules.py - poner en el mismo bloque envíos de un token público (tUSD) y uno con permisos (tSEC) y ver cómo cambia el resultado
# Lee: AIPORT_ROOT/toy/toyledger.py (nombres y montos inventados)
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch03/out/.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
import toyledger as T  # noqa: E402

S = T.SCALE
led = T.Ledger(T.Clock(4 * 86400 + 15 * 3600))
W = {n: T.Wallet() for n in ("alice", "bob", "carol")}
for w in W.values():
    led.register(w)
A = {n: w.address for n, w in W.items()}
usd, sec = T.Token("tUSD", "admin"), T.PermissionedToken("tSEC", "admin")
sec.add_trusted_issuer("admin", "emisor1")
sec.register_claim("emisor1", A["alice"], "KYC")
sec.register_claim("emisor1", A["bob"], "KYC")
usd.mint("admin", A["alice"], 100 * S)
sec.mint("admin", A["alice"], 50 * S)


def block(title, jobs):
    ids = [(name, led.submit(W[frm], tok, A[to], amt * S, name)) for name, frm, tok, to, amt in jobs]
    led.produce_block()
    print(title)
    for name, i in ids:
        print(f"  {name}: {led.txs[i]['status']} {led.txs[i]['error'] or ''}".rstrip())


def balances():
    for tok in (usd, sec):
        print("  saldo", tok.symbol, {n: tok.balance_of(a) / S for n, a in A.items()})


block("[Bloque 1] enviar ambos tokens a la misma persona", [
    ("tUSD 10 -> carol", "alice", usd, "carol", 10),
    ("tSEC 10 -> carol", "alice", sec, "carol", 10),
    ("tSEC 10 -> bob", "alice", sec, "bob", 10)])
balances()
try:
    sec.register_claim("emisor2", A["carol"], "KYC")
except T.LedgerError as e:
    print("Un emisor fuera de la lista pone una prueba:", e.code)

sec.trusted.discard("emisor1")  # quitar de la lista solo un emisor
print("\nElegibles tras quitar emisor1:", [n for n, a in A.items() if sec.is_verified(a)] or "nadie",
      "| registros de prueba que quedan", sum(len(c) for c in sec.claims.values()))
block("[Bloque 2] después de quitar el emisor", [
    ("tSEC 5 -> alice", "bob", sec, "alice", 5),
    ("tUSD 5 -> alice", "carol", usd, "alice", 5)])
balances()

print("\nOrden de revisión (qué se atrapa primero cuando fallan varias cosas)")
for label, frm, to, amt in (("monto 0, sin elegibilidad", "bob", "carol", 0), ("saldo corto, sin elegibilidad", "bob", "carol", 999),
                            ("el que envía no es elegible", "bob", "carol", 1)):
    try:
        sec.transfer(A[frm], A[to], amt * S)
    except T.LedgerError as e:
        print(f"  {label} -> {e.code}")
