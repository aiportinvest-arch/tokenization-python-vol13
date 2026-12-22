# 포트폴리오 세 칸(현금·가상자산·사모)에 놓을 수 있는 유형을 사이트 자료에서 뽑아 보관·유동성·접근 상태를 나란히 놓는다.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),vm=require('vm');
const T=vm.runInNewContext(fs.readFileSync(process.argv[1]+'/app/types_data.js','utf8')+';TYPES');
process.stdout.write(JSON.stringify(T.map(t=>({id:t.id,n:t.n,v:t.v,basis:t.basis,asof:t.asof,acc:t.accKind,risk:t.risk,verify:t.verify}))));
"""
T = {t["id"]: t for t in json.loads(subprocess.run(["node", "-e", JS, ROOT.as_posix()], capture_output=True, check=True).stdout)}
LAB = {"ok": "있음", "warn": "일부", "neu": "미확인", "bad": "낮음"}
ACC = {"some": "일부 가능", "limited": "제한", "unk": "미확인"}
# 칸 나누기는 이 책이 정했다(사이트에는 '칸'이라는 필드가 없다)
CELLS = {"현금": ["dep", "stb", "tsy"], "가상자산": ["cetf", "lst", "yield"], "사모": ["pcred", "pe", "infra"]}

for cell, ids in CELLS.items():
    print(f"[{cell} 칸]")
    for i in ids:
        t = T[i]
        size = "집계 없음" if t["v"] is None else f"{t['v']}B({t['basis']}, {t['asof']})"
        print(f"  {t['n']}\n    규모 {size} · 근거 {t['verify']} · 접근 {ACC.get(t['acc'], t['acc'])}"
              f" · 유동성 {LAB[t['risk']['l'][0]]} · 보관 {LAB[t['risk']['c'][0]]}")
used = [i for ids in CELLS.values() for i in ids]
blank = [T[i]["n"] for i in used if T[i]["risk"]["c"][0] == "neu"]
print(f"\n아홉 유형 가운데 보관이 '미확인'인 것 {len(blank)}개: " + ", ".join(blank))
print("유동성이 '있음'인 것:", [T[i]["n"] for i in used if T[i]["risk"]["l"][0] == "ok"] or "없음")
bases = {T[i]["basis"] for i in used if T[i]["v"] is not None}
print(f"규모가 있는 유형의 집계 기준 {len(bases)}가지 → 합계를 만들지 않는다: " + " / ".join(sorted(bases)))
