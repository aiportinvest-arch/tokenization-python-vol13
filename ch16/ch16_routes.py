# 사모 접근 경로 판정(paEval)을 파이썬으로 옮기고
# 조건 조합 전부에서 원본(node)과 같은지 맞춰 본다.
import json, os, re, subprocess, sys
from collections import Counter
from itertools import product
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch16/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = r"""
const s=require('fs').readFileSync(process.argv[1],'utf8');
const m=new Function('document',
 s+';return {PA,PA_ROUTES,paEval}')({addEventListener(){}});
const g=JSON.parse(process.argv[2]);
console.log(JSON.stringify({R:m.PA_ROUTES,O:g.map(p=>{
 Object.assign(m.PA,p);
 return m.PA_ROUTES.map(r=>m.paEval(r).t)})}));
"""
GRID = [dict(res=r, q=q, amt=a, hz=h) for r, q, a, h in
        product(("us", "non"), (0, 1, 2),
                (10, 25_000, 6_000_000), (0, 2, 6))]
r = subprocess.run(
    ["node", "-e", JS, str(APP / "priv_access.js"),
     json.dumps(GRID)], capture_output=True, text=True,
    encoding="utf-8", check=True)
D = json.loads(r.stdout); R = D["R"]

def pa_eval(r, p):
    note = r.get("note", "")
    if r["need"] < 0:
        return "미확인", "자료"
    if (r["res"] == "us" and p["res"] != "us") or \
       (r["res"] == "non" and p["res"] == "us"):
        return "제한", "거주"
    if p["q"] < r["need"]:
        return "제한", "자격"
    if p["amt"] < r["min"]:
        return "제한", "금액"
    if r["cyc"] > p["hz"]:
        return "조건부", "환금 주기"
    if r["tag"] == "neu" or re.search("미확인|막은", note):
        return "조건부", "메모"
    return "가능", "-"

same = sum(pa_eval(r, p)[0] == o
           for p, row in zip(GRID, D["O"])
           for r, o in zip(R, row))
print(f"조건 {len(GRID)} x 경로 {len(R)} ="
      f" {len(GRID) * len(R)}칸, 원본과 같음 {same}")

def show(title, p, ref=None):   # ref 가 있으면 바뀐 행만
    rows = [(r["n"], *pa_eval(r, p)) for r in R]
    print(f"\n{title}", dict(Counter(t for _, t, _ in rows)))
    for i, (n, t, w) in enumerate(rows):
        if ref is None or ref[i] != rows[i]:
            print(f"  {t} ({w}) {n}")
    return rows
base = dict(res="us", q=0, amt=25_000, hz=6)
b0 = show("기본 조건", base)
print("\n아래 둘은 기본 조건과 달라진 행만 적는다")
show("시점만 0개월로", dict(base, hz=0), b0)
show("미국 밖·적격 구매자·$6M",
     dict(res="non", q=2, amt=6_000_000, hz=6), b0)
best = max(GRID, key=lambda p: sum(
    pa_eval(r, p)[0] == "가능" for r in R))
print("\n'가능'이 가장 많은 조건:", best)
tm = [r["n"] for r in R if r["tag"] == "warn"
      and pa_eval(r, base)[0] == "가능"]
print("근거 미대조인데 '가능'으로 나온 경로:", tm)
