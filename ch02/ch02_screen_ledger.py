# ch02_screen_ledger.py - 화면 원장(token.js)을 node 에서 돌려, 무엇을 고치면 '해시 연결 검증'이 알아채는지 본다
# 읽는 자료: AIPORT_ROOT/app/token.js 의 '모의 시계'부터 '송금 UI' 앞까지
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# 화면에 그리는 함수는 빈 껍데기로 바꾸고 원장 부분만 떼어 실행한다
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
  await send(M.ADDR.carol,7,'c');await M.produceBlock();      // '테스트 거래 추가' 단추가 부르는 모양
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
    print(f"블록 #{n}  거래 {k}건  지문 {h}")
print("손대지 않은 사슬 ->", d["clean"])
print("블록 #2 거래 목록에 forged ->", d["list"], "(변조 시험 단추와 같음)")
print("복원 ->", d["restored"])
print("블록 #2 거래의 금액 5 -> 500 ->", d["amount"])
print("블록 #2 거래의 상태를 실패로 ->", d["status"])
print("bob 의 잔액에 900 더하기 ->", d["balance"])
print("carol 이 받은 돈: 이름 칸", d["carolName"], "tUSD, 주소 칸", d["carolAddr"], "tUSD")
print("모든 칸의 합계:", d["sum"], "tUSD")
