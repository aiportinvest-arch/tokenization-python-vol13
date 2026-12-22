# ch04_states.py - 화면 원장(token.js)으로 100 tUSD 를 보내고 블록마다 상태를 적는다. 재시도, 서명 불일치, 지연도 넣어 본다
# 읽는 자료: AIPORT_ROOT/app/token.js 의 원장 부분, toy/toyledger.py (모두 테스트 값)
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다.")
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
 // 화면의 '같은 요청으로 재시도' 단추가 보내는 모양(token.js:173): 받는 곳 'x', 빈 실행
 const re=await M.submitTx({kind:'transfer',to:'x',req:'bad-1',run(){}});await M.produceBlock();
 out.retry={dup:!!re.dup,status:M.status(re.id),amt:M.L.txs[re.id].amt,me:M.bal.tUSD.me/M.S,bob:M.bal.tUSD.bob/M.S};
 console.log(JSON.stringify(out))})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
for key, name in (("m0", "정상"), ("m1", "지연")):
    m = d[key]
    print(f"[{name}] 수수료 {m['fee']} tUSD")
    for n, sec, st in m["rows"]:
        print(f"  블록 {n}  +{sec:>2}초  {st}")
    print(f"  재시도: 중복 {m['dup']}, 거래 {m['txs']}건, 나 {m['me']}, 받는 사람 {m['bob']}")
for title, k in (("서명 불일치", "bad"), ("거절 뒤 재시도", "retry")):
    print(f"[{title}]")
    for a, b in d[k].items():
        print(f"  {a}: {b}")

# 같은 송금을 파이썬 토이 원장으로
S = T.SCALE
led = T.Ledger(T.Clock(4 * 86400 + 15 * 3600))
me, bob = T.Wallet(), T.Wallet()
led.register(me), led.register(bob)
usd = T.Token("tUSD", "관리자")
usd.mint("관리자", me.address, 1000 * S)
tx = led.submit(me, usd, bob.address, 100 * S, "send-1")
seq = [led.status(tx)]
while seq[-1] != "finalized":
    led.produce_block()
    seq.append(led.status(tx))
print("[toyledger.py]", " -> ".join(seq))
print("  화면 원장과 같은 순서:", seq == [x[2] for x in d["m0"]["rows"]])
print("  재시도가 돌려준 ID 가 같다:", led.submit(me, usd, bob.address, 100 * S, "send-1") == tx)
print("  나", usd.balance_of(me.address) / S, "/ 받는 사람", usd.balance_of(bob.address) / S, "(수수료 없음)")
