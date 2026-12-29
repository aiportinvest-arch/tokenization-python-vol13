# ch04_fee_edge.py - if you send everything you hold, where does the fee come from? Move the screen ledger's fee check and compare
# Reads: the ledger part of AIPORT_ROOT/app/token.js (test values)
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the saved output files in ch04/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const src=require('fs').readFileSync(process.argv[1]+'/app/token.js','utf8');
let core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const FIND="(bal.tUSD[tx.from]||0)<tx.fee",FIX="(bal.tUSD[tx.from]||0)<tx.fee+(tx.tok==='tUSD'?tx.amt:0)";
if(!core.includes(FIND))throw new Error('fee check line not found');
const load=c=>new Function(`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},
 setInterval=()=>{},renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`
 +c+';return {S,L,bal,mkKey,submitTx,transferNow,produceBlock}')();
(async()=>{const out=[];
 for(const [name,c] of [['current code',core],['amount added to the check',core.replace(FIND,FIX)]])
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
        print(f"[{name}] starting balance 1,000, fee 0.4 tUSD")
        last = name
    print(f"  send {amt} -> {st} {err or ''}")
    print(f"      me {me}, recipient {bob}, fee entry {fees}, total {total:,.0f}")
