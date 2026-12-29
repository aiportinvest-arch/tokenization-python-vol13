# ch03_chain_switch.py - run twice and compare what the screen's Public/Permissioned chain button actually changes in the ledger
# Reads: AIPORT_ROOT/app/token.js (ledger part), app/protocol_view.js (chain description, function table). All values are test values
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the saved output files in ch03/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),R=process.argv[1];
const src=fs.readFileSync(R+'/app/token.js','utf8'),pv=fs.readFileSync(R+'/app/protocol_view.js','utf8');
const core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const line=s=>pv.split('\n').find(x=>x.startsWith(s));
const fns=pv.slice(pv.indexOf('const FNS={'),pv.indexOf('const FNSEL'));
const load=()=>new Function(`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},
 setInterval=()=>{},renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`
 +core+line('const chainInfo=')+fns+
 ';return {S,L,bal,state,cong,FIN,feeNow,chainInfo,FNS,checkTransfer,ctl,mkKey,submitTx,transferNow,produceBlock,status}')();
(async()=>{const out={runs:[],order:[]};
 for(const chain of ['public','perm']){
  const M=load(),{S,L}=M;M.state.chain=chain;await M.mkKey('me');
  const go=(tok,to,amt)=>M.submitTx({kind:'transfer',to,tok,amt:amt*S,run(){M.transferNow(tok,'me',to,amt*S)}});
  const a=await go('tUSD','dave',10),b=await go('tSEC','dave',10);
  await M.produceBlock();let n=1;
  while(M.status(a.id)!=='finalized'){await go('tUSD','bob',1);await M.produceBlock();n++}
  const ci=M.chainInfo(),x=L.txs[a.id],y=L.txs[b.id];
  const fees=[0,1,2].map(i=>{M.cong.lvl=i;return M.feeNow()/S});M.state.mode=1;fees.push(M.feeNow()/S);
  out.runs.push({chain,nodes:ci.nodes,fin:M.FIN(),blocks:n,fees,tusd:x.status,fee:x.fee/S,
    tsec:y.status+' '+y.err,tsecCharged:JSON.stringify(y.bf)!==JSON.stringify(y.af)});
  if(chain==='public'){out.gas=M.FNS.transfer.gas;out.kinds=Object.keys(M.FNS).length;
   out.base=Math.round(x.fee*.8)/S;out.prio=Math.round(x.fee*.2)/S;
   const c=(l,...q)=>out.order.push([l,M.checkTransfer(...q)]);
   c('amount 0','tSEC','bob','dave',0);c('short balance + not eligible','tSEC','bob','dave',5*S);
   M.ctl.frozen.tSEC.add('dave');c('frozen + not eligible','tSEC','me','dave',5*S);
   M.ctl.paused.tSEC=true;c('paused + frozen + not eligible','tSEC','me','dave',5*S)}}
 console.log(JSON.stringify(out))})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
pub, perm = d["runs"]
for label, k in (("Validators drawn", "nodes"), ("Later blocks needed for finality", "fin"), ("Blocks from submission to finality", "blocks"),
                 ("Fee (low/normal/high/delay)", "fees"), ("tUSD 10 -> address off the list", "tusd"),
                 ("Fee of that transaction", "fee"), ("tSEC 10 -> address off the list", "tsec"), ("Did the failed transaction change a balance", "tsecCharged")):
    print(f"{label}\n    public {pub[k]} | permissioned {perm[k]}")
print("\nFunction table:", d["kinds"], "entries, transfer gas", d["gas"], "units")
print(f"Fee display: {pub['fee']} = base {d['base']} + priority {d['prio']}")
print(f"Value of one gas unit: {pub['fee'] / d['gas'] * 1e6:.3f} millionths of 1 tUSD")
print("\nCheck order of the screen ledger")
for label, code in d["order"]:
    print(f"  {label} -> {code}")
