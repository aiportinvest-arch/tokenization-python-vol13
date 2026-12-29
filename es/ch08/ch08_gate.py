# Liquida y reclama ciclo por ciclo las dos escenas de la compuerta de reembolso en el libro de Python y en ledger.js; también el caso de un reclamo aplazado. Valores de prueba.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch08/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import FundToken, Token, SCALE as S


def make(reqs):
    usd = Token("tUSD", "admin")
    f = FundToken("tFUND", "admin", usd, "TREASURY")
    usd.mint("admin", "TREASURY", 10_000 * S)
    f.add_trusted_issuer("admin", "kyc")
    for i, q in enumerate(reqs):
        who = f"inversor{i + 1}"
        f.register_claim("kyc", who, "KYC")
        f.mint("admin", who, q * S)
        f.request_redeem(who, q * S)
    return f


def cycles(cap, nav, reqs, claimers=None):
    f, out = make(reqs), []
    f.set_nav("admin", nav)
    for k in range(1, 6):
        total = f.settle_cycle("admin", cap * S)
        if total == 0:
            break
        row = [[r["pay_shares"], r["cash"], r["state"]] for r in f.requests.values()]
        out.append([total, row])
        for rid, r in f.requests.items():
            if r["state"] in ("partial", "claimable") and (claimers is None or rid in claimers):
                f.claim(r["owner"], rid)
    return out


JS = r"""
const L=require(process.argv[1]),S=1000000n,[cap,nav,reqs]=JSON.parse(process.argv[2]);const u=new L.Token('tUSD','admin'),f=new L.FundToken('tFUND','admin',u,'TREASURY');
u.mint('admin','TREASURY',10000n*S);f.addTrustedIssuer('admin','kyc');reqs.forEach((q,i)=>{const w='u'+i;f.registerClaim('kyc',w,'KYC');f.mint('admin',w,BigInt(q)*S);f.requestRedeem(w,BigInt(q)*S)});
f.setNav('admin',BigInt(nav));const o=[];for(let k=0;k<5;k++){const t=f.settleCycle('admin',BigInt(cap)*S);if(t===0n)break;const R=Object.entries(f.requests);
o.push([Number(t),R.map(([i,r])=>[Number(r.paySharesN),Number(r.cash),r.state])]);R.forEach(([i,r])=>{if(['partial','claimable'].includes(r.state))f.claim(r.owner,i)})}console.log(JSON.stringify(o))"""
for cap, nav, reqs in ((60, 1_000_000, [80, 40]), (100, 1_040_000, [150, 20]), (60, 996_551, [80, 40])):
    py = cycles(cap, nav, reqs)
    js = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js"), json.dumps([cap, nav, reqs])], capture_output=True, check=True).stdout)
    print(f"[límite {cap} part. | solicitudes {reqs} | precio {nav / S:.6f}] igual que ledger.js: {py == js}")
    for k, (total, row) in enumerate(py, 1):
        pays = " / ".join(f"{p / S:.6f} part. -> {c / S:.6f} tUSD ({st})" for p, c, st in row)
        print(f"  ciclo {k} en cola {total / S:.6f} | {pays}")
        print(f"         total pagado {sum(p for p, _, _ in row)} unidades mínimas, falta para el límite {min(cap * S, total) - sum(p for p, _, _ in row)}")

print("[Si se aplaza el reclamo] límite 60, solicitudes [80, 40], solo reclama el inversor 2")
for k, (total, row) in enumerate(cycles(60, 1_000_000, [80, 40], claimers={2}), 1):
    print(f"  ciclo {k} cola que entra en la liquidación {total / S:.2f} | inversor 1 {row[0][2]} | inversor 2 {row[1][2]}")
