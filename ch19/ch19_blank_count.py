# 사이트가 스스로 적은 빈칸(8건)과 대표 상품의 출처 대조 상태를 자료에서 다시 센다.
import json, os, re, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "panels_dyn.js").read_text(encoding="utf-8")
line = next(x for x in src.splitlines() if x.startswith("ANX[7]"))
rows = re.findall(r"\['([^']+)','(빈칸|구축 안 함|대체값)','([^']+)'\]", line)
print(f"빈칸·출처 화면의 줄 {len(rows)}건:", dict(Counter(r[1] for r in rows)))
for q in ("rwa.xyz", "수수료", "개인"):
    hit = [r[0] for r in rows if q in (r[0] + " " + r[2]).lower()]
    print(f"  검색 '{q}' → {len(hit)}건 {hit}")

types = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))["types"]
names = dict(re.findall(r"^\{id:'(\w+)',n:'(.*?)'", (ROOT / "app" / "types_data.js").read_text(encoding="utf-8"), re.M))
tot = Counter()
print("\n유형별 대표 상품의 대조 상태(대조·수정 반영·일부 미확인 / 상품 수)")
for k, v in types.items():
    c = Counter((p.get("vf") or {}).get("code") or "unk" for p in v["products"])
    tot += c
    n = len(v["products"])
    print(f"  {names.get(k, k)}: {c['ok']}·{c['fix']}·{c['unk']} / {n}" + ("  ← 막대에서 빠짐" if n == 0 else ""))
n = sum(tot.values())
print(f"합계 {n}개: 대조 {tot['ok']}({tot['ok'] / n:.0%}) · 수정 반영 {tot['fix']}({tot['fix'] / n:.0%}) · 일부 미확인 {tot['unk']}({tot['unk'] / n:.0%})")
novf = sum("vf" not in p for v in types.values() for p in v["products"])
print("대조 정보(vf) 칸이 아예 없는 상품:", novf)
