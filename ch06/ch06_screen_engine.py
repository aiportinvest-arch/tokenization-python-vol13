# 화면 엔진(token.js)의 서명·장부 부분을 잘라 node 에서 그대로 돌리고, 실패한 거래의 수수료가 실제로 빠지는지 본다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
src = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8")
a = src.index("/* ---------- 서명(WebCrypto")
b = src.index("/* ---------- 송금 UI")
part = src[a:b].replace("setInterval(()=>{produceBlock()},3000);", "")

JS = r"""
const S=1e6,state={chain:'public',mode:0,lost:false},clock={t:4*86400+15*3600};let FEE_NOW=400000;
const rng=()=>0.9,feeNow=()=>FEE_NOW,none=()=>{};const toast=none,renderLedger=none,renderClock=none,refreshDyn=none;
""" + part + r"""
(async()=>{const out=[];
const one=async(name,o)=>{const u=bal.tUSD.me,f=bal.tUSD.FEES;let r;try{r=await submitTx(o)}catch(e){out.push([name,'서명 못 함',e.code,'-',0,0]);return}
 if(!r.rejected&&!r.dup)await produceBlock();const t=L.txs[r.id];
 out.push([name,r.dup?'중복':t.status,t.err,t.block,(t.fee||0)/S,(bal.tUSD.FEES-f)/S,(bal.tUSD.me-u)/S])};
await mkKey('me');
const tr=(tok,to,n,x={})=>({kind:'transfer',to,tok,amt:n*S,req:'r'+Math.random(),run(){transferNow(tok,'me',to,n*S)},...x});
await one('tUSD 100 -> 허용 목록 밖 주소',tr('tUSD','dave',100));
await one('tSEC 10 -> 허용 목록 밖 주소',tr('tSEC','dave',10));
await one('tUSD 5000 (잔액 초과)',tr('tUSD','bob',5000));
await one('서명 뒤 내용 변조',tr('tUSD','bob',100,{tamper:true}));
const same=tr('tUSD','bob',50,{req:'same'});await one('tUSD 50, 요청 ID same',same);await one('같은 요청 ID 재제출',same);
state.lost=true;await one('키 분실 상태에서 송금',tr('tUSD','bob',1));
state.lost=false;for(let i=0;i<2;i++)await produceBlock();
console.log(JSON.stringify({out,bal:bal.tUSD,blocks:L.blocks.length,sig:[L.sigOk,L.sigTot],chain:await verifyChain()}))})();"""
r = subprocess.run(["node", "-"], input=JS.encode("utf-8"), capture_output=True)
if r.returncode:
    sys.exit(r.stderr.decode("utf-8", "replace")[-400:])
d = json.loads(r.stdout.decode("utf-8"))
print("장면 | 상태 | 이유 | 블록 | 적힌 수수료 | 실제 걷힌 수수료")
for row in d["out"]:
    name, st, err, blk, fee, got = row[:6]
    print(f"- {name} | {st} | {err or '-'} | {blk or '-'} | {fee:.2f} | {got:.2f}")
print("내 tUSD", d["bal"]["me"] / 1e6, "| 허용 목록 밖 주소의 tUSD", d["bal"]["dave"] / 1e6, "| 수수료 계정", d["bal"]["FEES"] / 1e6)
print("서명 검증", f"{d['sig'][0]}/{d['sig'][1]}", "| 블록", d["blocks"], "| 해시 체인 검사(0이면 정상)", d["chain"])
