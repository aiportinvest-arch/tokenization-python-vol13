# ch03_chain_switch.py - 화면의 '공개 체인 / 허가형 체인' 단추가 원장에서 실제로 무엇을 바꾸는지 두 번 돌려 비교한다
# 읽는 자료: AIPORT_ROOT/app/token.js(원장 부분), app/protocol_view.js(체인 설명, 함수 표). 값은 모두 테스트 값
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다.")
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
   c('금액 0','tSEC','bob','dave',0);c('잔액 부족 + 자격 없음','tSEC','bob','dave',5*S);
   M.ctl.frozen.tSEC.add('dave');c('동결 + 자격 없음','tSEC','me','dave',5*S);
   M.ctl.paused.tSEC=true;c('정지 + 동결 + 자격 없음','tSEC','me','dave',5*S)}}
 console.log(JSON.stringify(out))})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
pub, perm = d["runs"]
for label, k in (("그림의 검증자 수", "nodes"), ("확정에 필요한 뒤 블록", "fin"), ("제출부터 확정까지 블록", "blocks"),
                 ("수수료(낮음/보통/높음/지연)", "fees"), ("tUSD 10 -> 목록 밖 주소", "tusd"),
                 ("그 거래의 수수료", "fee"), ("tSEC 10 -> 목록 밖 주소", "tsec"), ("실패 거래가 잔액을 바꿨나", "tsecCharged")):
    print(f"{label}\n    공개 {pub[k]} | 허가형 {perm[k]}")
print("\n함수 표", d["kinds"], "개, transfer 가스", d["gas"], "단위")
print(f"수수료 표시: {pub['fee']} = 기본 {d['base']} + 우선 {d['prio']}")
print(f"가스 한 단위 값: {pub['fee'] / d['gas'] * 1e6:.3f} 백만분의 1 tUSD")
print("\n화면 원장의 검사 순서")
for label, code in d["order"]:
    print(f"  {label} -> {code}")
