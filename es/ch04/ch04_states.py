# ch04_states.py - enviar 100 tUSD con el libro de la pantalla (token.js) y anotar el estado por bloque; también reintento, firma mala y retraso
# Lee: la parte del libro de AIPORT_ROOT/app/token.js, toy/toyledger.py (todo valores de prueba)
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch04/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
import toyledger as T  # noqa: E402

JS = r"""
const src=require('fs').readFileSync(process.argv[1]+'/app/token.js','utf8');
const core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const load=()=>new Function(`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},
 setInterval=()=>{},renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`
 +core+';rng=()=>.99;return {S,L,bal,clock,state,mkKey,submitTx,transferNow,produceBlock,status}')();
const pay=(M,req,more={})=>M.submitTx({kind:'transfer',to:'bob',amt:100*M.S,req,
  run(){M.transferNow('tUSD','me','bob',100*M.S)},...more});
(async()=>{const out={};
 for(const mode of [0,1]){const M=load();M.state.mode=mode;await M.mkKey('me');
  const t0=M.clock.t,r=await pay(M,'send-1'),rows=[[0,0,M.status(r.id)]];
  while(M.status(r.id)!=='finalized'){await M.produceBlock();
    rows.push([M.L.blocks.length,M.clock.t-t0,M.status(r.id)])}
  const again=await pay(M,'send-1');
  out['m'+mode]={rows,fee:M.L.txs[r.id].fee/M.S,dup:again.dup===true&&again.id===r.id,
    txs:Object.keys(M.L.txs).length,me:M.bal.tUSD.me/M.S,bob:M.bal.tUSD.bob/M.S}}
 const M=load();await M.mkKey('me');const bad=await pay(M,'bad-1',{tamper:true});
 out.bad={status:M.status(bad.id),err:M.L.txs[bad.id].err,pending:M.L.pending.length,
   sig:[M.L.sigOk,M.L.sigTot],seen:'bad-1' in M.L.seen,me:M.bal.tUSD.me/M.S};
 // la forma que envía el botón «Reintentar la misma solicitud» (token.js:173): destino 'x', sin acción
 const re=await M.submitTx({kind:'transfer',to:'x',req:'bad-1',run(){}});await M.produceBlock();
 out.retry={dup:!!re.dup,status:M.status(re.id),amt:M.L.txs[re.id].amt,me:M.bal.tUSD.me/M.S,bob:M.bal.tUSD.bob/M.S};
 console.log(JSON.stringify(out))})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
for key, name in (("m0", "normal"), ("m1", "retraso")):
    m = d[key]
    print(f"[{name}] comisión {m['fee']} tUSD")
    for n, sec, st in m["rows"]:
        print(f"  bloque {n}  +{sec:>2} s  {st}")
    print(f"  reintento: duplicado {m['dup']}, {m['txs']} tx, yo {m['me']}, destinatario {m['bob']}")
for title, k in (("firma que no coincide", "bad"), ("reintento tras el rechazo", "retry")):
    print(f"[{title}]")
    for a, b in d[k].items():
        print(f"  {a}: {b}")

# el mismo envío en el libro de juguete de Python
S = T.SCALE
led = T.Ledger(T.Clock(4 * 86400 + 15 * 3600))
me, bob = T.Wallet(), T.Wallet()
led.register(me), led.register(bob)
usd = T.Token("tUSD", "admin")
usd.mint("admin", me.address, 1000 * S)
tx = led.submit(me, usd, bob.address, 100 * S, "send-1")
seq = [led.status(tx)]
while seq[-1] != "finalized":
    led.produce_block()
    seq.append(led.status(tx))
print("[toyledger.py]", " -> ".join(seq))
print("  mismo orden que el libro de la pantalla:", seq == [x[2] for x in d["m0"]["rows"]])
print("  el reintento devuelve el mismo ID:", led.submit(me, usd, bob.address, 100 * S, "send-1") == tx)
print("  yo", usd.balance_of(me.address) / S, "/ destinatario", usd.balance_of(bob.address) / S, "(sin comisión)")
