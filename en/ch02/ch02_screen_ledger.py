# ch02_screen_ledger.py - run the screen ledger (token.js) in node and see which edits "Verify hash links" notices
# Reads: AIPORT_ROOT/app/token.js, from the simulated clock section up to the transfer UI section
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the saved output files in ch02/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# replace the drawing functions with empty shells and run only the ledger part
JS = r"""
const src=require('fs').readFileSync(process.argv[1]+'/app/token.js','utf8');
const core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const head=`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},setInterval=()=>{},
 renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`;
const M=new Function(head+core+
 ';return {S,L,bal,ADDR,clock,mkKey,submitTx,transferNow,produceBlock,verifyChain}')();
const {S,L,bal}=M,out={};
(async()=>{
  await M.mkKey('me');
  const send=(to,amt,req)=>M.submitTx({kind:'transfer',to,amt:amt*S,req,
    run(){M.transferNow('tUSD','me',to,amt*S)}});
  await send('bob',100,'a');await M.produceBlock();
  await send('carol',5,'b');await M.produceBlock();
  await send(M.ADDR.carol,7,'c');await M.produceBlock();      // the shape of the call made by the "add test transaction" button
  out.blocks=L.blocks.map(b=>[b.n,b.txs.length,b.hash.slice(0,8)]);
  out.clean=await M.verifyChain();
  const b=L.blocks[1],keep=b.txs.slice(),tx=L.txs[b.txs[0]];
  b.txs=b.txs.concat(['forged']);out.list=await M.verifyChain();b.txs=keep;
  out.restored=await M.verifyChain();
  tx.amt=500*S;out.amount=await M.verifyChain();tx.amt=5*S;
  tx.status='failed';out.status=await M.verifyChain();tx.status='included';
  bal.tUSD.bob+=900*S;out.balance=await M.verifyChain();bal.tUSD.bob-=900*S;
  out.carolName=bal.tUSD.carol/S;out.carolAddr=bal.tUSD[M.ADDR.carol]/S;
  out.sum=Object.values(bal.tUSD).reduce((a,c)=>a+c,0)/S;
  console.log(JSON.stringify(out));
})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
for n, k, h in d["blocks"]:
    print(f"block #{n}  tx {k}  hash {h}")
print("untouched chain ->", d["clean"])
print("forged added to #2 transaction list ->", d["list"], "(same as the tamper button)")
print("restored ->", d["restored"])
print("amount of the #2 transaction 5 -> 500 ->", d["amount"])
print("status of the #2 transaction set to failed ->", d["status"])
print("add 900 to bob's balance ->", d["balance"])
print("Money carol received: name entry", d["carolName"], "tUSD, address entry", d["carolAddr"], "tUSD")
print("Total of all entries:", d["sum"], "tUSD")
