# Dos casos en que el reclamo falla a la mitad: la bóveda vacía y una solicitud diminuta cuya parte queda en 0. Las dos implementaciones, lado a lado. Valores de prueba.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch08/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import FundToken, LedgerError, Token, SCALE as S


def fund(treasury, holders):
    usd = Token("tUSD", "admin")
    f = FundToken("tFUND", "admin", usd, "TREASURY")
    usd.mint("admin", "TREASURY", treasury)
    f.add_trusted_issuer("admin", "kyc")
    for who, sh in holders:
        f.register_claim("kyc", who, "KYC")
        f.mint("admin", who, sh)
        f.request_redeem(who, sh)
    return usd, f


def attempt(f, who, rid):
    try:
        f.claim(who, rid)
        return "éxito"
    except LedgerError as e:
        return e.code


print("1) La bóveda solo tiene 30 tUSD y se reclaman 50 participaciones (precio 1)")
usd, f = fund(30 * S, [("me", 50 * S)])
f.settle("admin", 1)
seen = [(f.supply / S, f.locked[1] / S)]
for _ in range(2):
    r = attempt(f, "me", 1)
    seen.append((f.supply / S, f.locked[1] / S))
    print("   reclamo ->", r, "| emisión", seen[-1][0], "| part. bloqueadas", seen[-1][1], "| dinero recibido", usd.balance_of("me") / S)
usd.mint("admin", "TREASURY", 100 * S)
print("   reclamo tras llenar la bóveda ->", attempt(f, "me", 1), "| dinero recibido", usd.balance_of("me") / S, "| emisión", f.supply / S)

JS = r"""const L=require(process.argv[1]),S=1000000n;const u=new L.Token('tUSD','admin'),f=new L.FundToken('tFUND','admin',u,'TREASURY');u.mint('admin','TREASURY',30n*S);
f.addTrustedIssuer('admin','kyc');f.registerClaim('kyc','me','KYC');f.mint('admin','me',50n*S);f.requestRedeem('me',50n*S);f.settle('admin',1);const o=[[Number(f.supply)/1e6,Number(f.locked[1])/1e6]];
for(let i=0;i<2;i++){try{f.claim('me',1)}catch(e){}o.push([Number(f.supply)/1e6,Number(f.locked[1])/1e6])}console.log(JSON.stringify(o))"""
js = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout)
print("   ¿ledger.js cambia igual la emisión y las part. bloqueadas?:", js == [list(x) for x in seen])


def claim_checked(f, who, rid):
    """Comprueba que el dinero pueda moverse antes de cambiar los registros."""
    r = f.requests[rid]
    if f.cash.balance_of(f.treasury) < r["cash"]:
        raise LedgerError("TREASURY_SHORT")
    return f.claim(who, rid)


usd, f = fund(30 * S, [("me", 50 * S)])
f.settle("admin", 1)
try:
    claim_checked(f, "me", 1)
except LedgerError as e:
    print("   con la comprobación al principio ->", e.code, "| emisión", f.supply / S, "| part. bloqueadas", f.locked[1] / S)

print("2) Una solicitud de 1 unidad mínima junto a otra grande de 1000 participaciones, límite 60")
usd, f = fund(5000 * S, [("big", 1000 * S), ("dust", 1)])
f.settle_cycle("admin", 60 * S)
print("   parte de la solicitud pequeña", f.requests[2]["pay_shares"], "| estado", f.requests[2]["state"], "| reclamo ->", attempt(f, "dust", 2), "| estado tras reclamar", f.requests[2]["state"])
