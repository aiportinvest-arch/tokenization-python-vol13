# ch04_fee_edge.py - 가진 돈을 전부 보내면 수수료는 어디서 나오나. 화면 원장의 수수료 검사 자리를 옮겨 비교한다
# 읽는 자료: AIPORT_ROOT/app/token.js 의 원장 부분 (테스트 값)
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const src=require('fs').readFileSync(process.argv[1]+'/app/token.js','utf8');
let core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const FIND="(bal.tUSD[tx.from]||0)<tx.fee",FIX="(bal.tUSD[tx.from]||0)<tx.fee+(tx.tok==='tUSD'?tx.amt:0)";
if(!core.includes(FIND))throw new Error('수수료 검사 줄을 찾지 못함');
const load=c=>new Function(`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},
 setInterval=()=>{},renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`
 +c+';return {S,L,bal,mkKey,submitTx,transferNow,produceBlock}')();
(async()=>{const out=[];
 for(const [name,c] of [['지금 코드',core],['검사에 금액을 더함',core.replace(FIND,FIX)]])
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
        print(f"[{name}] 처음 잔액 1,000, 수수료 0.4 tUSD")
        last = name
    print(f"  {amt} 보냄 -> {st} {err or ''}")
    print(f"      나 {me}, 받는 사람 {bob}, 수수료 칸 {fees}, 합계 {total:,.0f}")
