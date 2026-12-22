# ch01_two_ledgers.py - 화면이 쓰는 원장이 어느 파일인지 찾고, 두 원장의 은행 시계가 같은지 한 주를 시간마다 맞춰 본다
# 읽는 자료: AIPORT_ROOT/app/*.js, toy/toyledger.py  (node 를 쓴다)
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
import toyledger as T  # noqa: E402

# 1) 누가 TokenLedger(ledger.js 의 이름)를 쓰고, 누가 화면 원장 함수를 부르나
order = re.search(r"APPJS = \[(.*?)\]", (ROOT / "build.py").read_text(encoding="utf-8")).group(1)
files = re.findall(r'"([\w.]+)"', order)
print("세는 이름: A TokenLedger, B submitTx(, C produceBlock(, D verifyChain(")
print(f"{'file':<18}{'A':>4}{'B':>4}{'C':>4}{'D':>4}")
for f in files:
    src = (ROOT / "app" / f).read_text(encoding="utf-8")
    n = [len(re.findall(p, src)) for p in ("TokenLedger", r"submitTx\(", r"produceBlock\(", r"verifyChain\(")]
    if any(n):
        print(f"{f:<18}" + "".join(f"{x:>4}" for x in n))

# 2) 은행 시계 세 벌: toyledger.py, ledger.js, token.js 를 168시간에 대 본다
JS = r"""
const fs=require('fs'),R=process.argv[1];
const L=require(R+'/app/ledger.js');
const src=fs.readFileSync(R+'/app/token.js','utf8');
const pick=s=>src.split('\n').find(x=>x.startsWith(s));
const api=new Function('clock',pick('const bizOpen=')+pick('function nextBiz9(')+'return {bizOpen,nextBiz9}');
const out=[];
for(let h=0;h<168;h++){const c={t:h*3600},a=api(c);
  out.push([new L.Clock(h*3600).businessOpen(),a.bizOpen(),a.nextBiz9(h*3600)]);}
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
js = json.loads(r.stdout)
py = [T.Clock(h * 3600).business_open() for h in range(168)]
print("\n세 시계가 같은 시간:", sum(p == a == b for p, (a, b, _) in zip(py, js)), "/ 168")
print("은행이 열린 시간:", sum(py), f"/ 168 = {sum(py) / 168:.1%}")
wait = [0 if a else (n - h * 3600) / 3600 for h, (a, _, n) in enumerate(js)]
print(f"정시마다 현금화를 요청하면: 평균 {sum(wait) / 168:.1f}시간, 최장 {max(wait):.0f}시간")
h = wait.index(max(wait))
print("가장 오래 기다리는 요청 시각:", "월화수목금토일"[h // 24], f"{h % 24:02d}:00")
print("장부의 최종 확정:", 3 * 12, "초(블록 세 개), 어느 때나 같다")
