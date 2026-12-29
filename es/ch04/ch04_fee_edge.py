# ch04_fee_edge.py - si envía todo lo que tiene, ¿de dónde sale la comisión? Mover la revisión de comisión del libro de la pantalla y comparar
# Lee: la parte del libro de AIPORT_ROOT/app/token.js (valores de prueba)
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch04/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const src=require('fs').readFileSync(process.argv[1]+'/app/token.js','utf8');
let core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const FIND="(bal.tUSD[tx.from]||0)<tx.fee",FIX="(bal.tUSD[tx.from]||0)<tx.fee+(tx.tok==='tUSD'?tx.amt:0)";
if(!core.includes(FIND))throw new Error('no se encontró la línea de revisión de comisión');
const load=c=>new Function(`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},
 setInterval=()=>{},renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`
 +c+';return {S,L,bal,mkKey,submitTx,transferNow,produceBlock}')();
(async()=>{const out=[];
 for(const [name,c] of [['código actual',core],['monto sumado a la revisión',core.replace(FIND,FIX)]])
  for(const amt of [999.6,999.7,1000]){const M=load(c);await M.mkKey('me');const v=Math.round(amt*M.S);
   const r=await M.submitTx({kind:'transfer',to:'bob',amt:v,req:'x',run(){M.transferNow('tUSD','me','bob',v)}});
   await M.produceBlock();const x=M.L.txs[r.id],b=M.bal.tUSD;
   out.push([name,amt,x.status,x.err,b.me/M.S,b.bob/M.S,b.FEES/M.S,Object.values(b).reduce((a,q)=>a+q,0)/M.S])}
 console.log(JSON.stringify(out))})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
last = None
for name, amt, st, err, me, bob, fees, total in json.loads(r.stdout):
    if name != last:
        print(f"[{name}] saldo inicial 1,000, comisión 0.4 tUSD")
        last = name
    print(f"  enviar {amt} -> {st} {err or ''}")
    print(f"      yo {me}, destinatario {bob}, casilla de comisión {fees}, total {total:,.0f}")
