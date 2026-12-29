# Mete por igual los mecanismos de prevención y de arreglo en el libro de juguete de Python y en ledger.js y coteja los códigos de resultado. Todos los valores son de prueba.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch06/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import Clock, Escrow, GuardianRecovery, LedgerError, PermissionedToken, Token, SCALE as S


def code(fn):
    try:
        fn()
        return "correcto"
    except LedgerError as e:
        return e.code


clk = Clock(0)
usd, sec = Token("tUSD", "admin"), PermissionedToken("tSEC", "admin")
usd.mint("admin", "me", 100 * S)
sec.add_trusted_issuer("admin", "kyc")
sec.register_claim("kyc", "me", "KYC")
sec.mint("admin", "me", 50 * S)
esc, h = Escrow(clk), Escrow.h
py = [("tSEC 10 fuera de la lista", code(lambda: sec.transfer("me", "dave", 10 * S))),
      ("enviar 500, más que el saldo", code(lambda: usd.transfer("me", "bob", 500 * S))),
      ("enviar 0 tUSD", code(lambda: usd.transfer("me", "bob", 0)))]
e1 = esc.create(usd, "me", 30 * S, h("s3cret"), 3600)
py += [("escrow 1: secreto equivocado", code(lambda: esc.claim(e1, "wrong", "carol"))),
       ("escrow 1: secreto correcto", code(lambda: esc.claim(e1, "s3cret", "carol"))),
       ("escrow 1: reclamar otra vez", code(lambda: esc.claim(e1, "s3cret", "mallory")))]
e2 = esc.create(usd, "me", 20 * S, h("other"), 3600)
py.append(("escrow 2: reembolso antes", code(lambda: esc.refund(e2))))
clk.advance(3600)
py += [("escrow 2: reclamo tras vencer", code(lambda: esc.claim(e2, "other", "carol"))),
       ("escrow 2: reembolso tras vencer", code(lambda: esc.refund(e2)))]
bal = [usd.balance_of(x) / S for x in ("me", "carol", "ESCROW")]

JS = r"""
const L=require(process.argv[1]),S=1000000n,clk=new L.Clock(0),o=[];const run=f=>{try{f();o.push('correcto')}catch(e){o.push(e.code)}};
const usd=new L.Token('tUSD','admin'),sec=new L.PermissionedToken('tSEC','admin'),esc=new L.Escrow(clk);
usd.mint('admin','me',100n*S);sec.addTrustedIssuer('admin','kyc');sec.registerClaim('kyc','me','KYC');sec.mint('admin','me',50n*S);
run(()=>sec.transfer('me','dave',10n*S));run(()=>usd.transfer('me','bob',500n*S));run(()=>usd.transfer('me','bob',0n));
const a=esc.create(usd,'me',30n*S,'H1',3600);run(()=>esc.claim(a,'x','carol'));run(()=>esc.claim(a,'H1','carol'));run(()=>esc.claim(a,'H1','mallory'));
const b=esc.create(usd,'me',20n*S,'H2',3600);run(()=>esc.refund(b));clk.advance(3600);run(()=>esc.claim(b,'H2','carol'));run(()=>esc.refund(b));
console.log(JSON.stringify([o,['me','carol','ESCROW'].map(x=>Number(usd.balanceOf(x))/1e6)]))"""
js, jbal = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout.decode("utf-8"))
for (name, a), b in zip(py, js):
    print(f"{name:<32} Python {a:<13} ledger.js {b:<13} {'iguales' if a == b else 'distintos'}")
print("tUSD al final: yo %.2f | carol %.2f | ESCROW %.2f" % tuple(bal), "| las dos implementaciones coinciden:", bal == jbal)

print("Recuperación con guardianes (solo en el libro de juguete de Python)")
g = GuardianRecovery(clk, ["g1", "g2", "g3"])
g.start("nueva clave pública")
print("  ejecutar antes de aprobar   ", code(g.execute))
print("  aprobación de alguien ajeno ", code(lambda: g.approve("x")))
g.approve("g1"); g.approve("g1")
print("  g1 aprobó dos veces         ", code(g.execute))
g.approve("g2")
print("  justo tras aprobar g2       ", code(g.execute))
clk.advance(86400)
print("  24 horas después            ", code(g.execute))
