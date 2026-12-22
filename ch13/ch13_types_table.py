# 18유형 표의 필터·정렬을 파이썬으로 옮기고
# 원본 tyRows(node 실행)와 순서까지 같은지 맞춰 본다.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch13/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"

JS = r"""
const fs=require('fs');const [d,u,q]=process.argv.slice(1);
const rd=f=>fs.readFileSync(f,'utf8');
const document={addEventListener(){}};
const fetch=()=>Promise.reject(0);const window={};
const f=new Function('document','fetch','window',
 rd(d)+rd(u)+';return {TYPES,STDLV,ty,tyRows}');
const m=f(document,fetch,window);
const runs=JSON.parse(q).map(s=>{
 Object.assign(m.ty,s);return m.tyRows().map(t=>t.id)});
console.log(JSON.stringify({T:m.TYPES,S:m.STDLV,runs}));
"""
BASE = {"g": "all", "a": "all", "v": "all", "k": "v", "d": -1}
CASES = [("전체", {}), ("묶음=가상자산", {"g": "가상자산"}),
         ("근거=미확인", {"v": "미확인"}),
         ("근거=대조", {"v": "대조"}),
         ("접근=제한", {"a": "limited"}),
         ("접근=일부 가능", {"a": "some"}),
         ("규모 오름차순", {"d": 1}),
         ("표준화 내림차순", {"k": "std"})]
q = [dict(BASE, **c) for _, c in CASES]
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js"),
     str(APP / "types_ui.js"), json.dumps(q)],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
D = json.loads(r.stdout); T = D["T"]; STD = D["S"]
NAME = {t["id"]: t["n"] for t in T}

def ty_rows(s):
    hit = [t for t in T
           if s["g"] in ("all", t["g"])
           and s["a"] in ("all", t["accKind"])
           and s["v"] in ("all", t["verify"])]
    if s["k"] == "std":
        key = lambda t: STD.get(t["id"], 0) * s["d"]
    else:       # 규모: 빈 값은 -1 로 친다
        key = lambda t: (-1 if t["v"] is None
                         else t["v"]) * s["d"]
    return [t["id"] for t in sorted(hit, key=key)]

for (label, _), s, js in zip(CASES, q, D["runs"]):
    py = ty_rows(s)
    mark = "일치" if py == js else "다름"
    print(f"{label}: {len(py)}행, 원본과 {mark}")
    print("   앞 3행:", " / ".join(NAME[i] for i in py[:3]))
print("묶음별:", dict(Counter(t["g"] for t in T)))
print("접근별:", dict(Counter(t["accKind"] for t in T)))
print("근거별:", dict(Counter(t["verify"] for t in T)))
print("규모 없음:", sum(t["v"] is None for t in T))
print("가상자산 4행:", [NAME[i] for i in ty_rows(q[1])])
print("이름이 '가능'인 접근 값:",
      [t["id"] for t in T if t["accKind"] == "open"] or "없음")
