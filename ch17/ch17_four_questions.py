# 사이트의 18유형 자료에서 네 질문의 상태를 세고, 변경 알림의 초기 기록이 어디에 있는지 확인한다.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch17/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),vm=require('vm');const R=process.argv[1];
const types=vm.runInNewContext(fs.readFileSync(R+'/app/types_data.js','utf8')+';TYPES');
const src=fs.readFileSync(R+'/app/panels_dyn.js','utf8');
const dyn=vm.runInNewContext(src.slice(src.indexOf('const dyn='),src.indexOf('function simStr'))+';dyn');
process.stdout.write(JSON.stringify({types:types.map(t=>({id:t.id,n:t.n,g:t.g,acc:t.accKind,risk:t.risk})),log:dyn.log}));
"""
D = json.loads(subprocess.run(["node", "-e", JS, ROOT.as_posix()], capture_output=True, check=True).stdout)
Q = {"i": "발행자", "l": "유동성", "g": "법적 지위", "c": "보관"}
LAB = {"ok": "있음", "warn": "일부", "neu": "미확인", "bad": "낮음"}
types = D["types"]

print(f"유형 {len(types)}개 × 네 질문 = {len(types) * 4}칸")
tot = Counter()
for k, q in Q.items():
    c = Counter(LAB[t["risk"][k][0]] for t in types)
    tot += c
    print(f"  {q:<5} " + " · ".join(f"{s} {c[s]}" for s in LAB.values()))
print("  합계  " + " · ".join(f"{s} {tot[s]}" for s in LAB.values()))

print("\n개인 접근이 '일부 가능'(some)인 유형")
for t in types:
    if t["acc"] == "some":
        print(f"  {t['n']}: " + " · ".join(f"{q} {LAB[t['risk'][k][0]]}" for k, q in Q.items()))
full = [t["n"] for t in types if all(t["risk"][k][0] == "ok" for k in Q)]
none = [t["n"] for t in types if all(t["risk"][k][0] == "neu" for k in Q)]
print("네 칸 모두 '있음':", full or "없음")
print("네 칸 모두 '미확인':", ", ".join(none))

print("\n변경 알림 초기 기록")
names = {t["n"] for t in types}
man = (ROOT / "data" / "manual.json").read_text(encoding="utf-8")
tok = (ROOT / "data" / "token.json").read_text(encoding="utf-8")
for x in D["log"]:
    print(f"  {x['d']} | {x['t']} | 상태 {x['s']} | 유형 이름과 같음 {x['t'] in names}"
          f" | manual.json 에 있음 {x['c'] in man} | token.json 에 있음 {x['c'] in tok}")
