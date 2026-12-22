# 대표 상품 자료에 실제로 채워진 숫자 칸을 센다.
import json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch14/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads((ROOT / "data" / "products.json")
               .read_text(encoding="utf-8"))
P = {k: v["products"] for k, v in D["types"].items()}
KEYS = ("price", "mcap", "tvl", "apy")
allp = [p for ps in P.values() for p in ps]
print("수집:", D["built"], "오류:", D["errors"])
print(f"유형 {len(P)}, 상품 {len(allp)},"
      f" 숫자 {sum(len(p['live']) for p in allp)}")
print("칸별:", {k: sum(k in p["live"] for p in allp)
               for k in KEYS})
print("숫자가 하나도 없는 상품:",
      sum(not p["live"] for p in allp))
LAB = {"ok": "대조", "fix": "수정 반영", "unk": "일부 미확인"}
print("대조 상태:", dict(Counter(
    LAB[p["vf"]["code"]] for p in allp if p.get("vf"))))

# 14장의 일곱 유형
SEVEN = ["tsy", "dep", "stb", "yield", "eq", "bond", "wal"]
print("\n유형   상품 가격 시총 TVL APY")
for t in SEVEN:
    n = [sum(k in p["live"] for p in P[t]) for k in KEYS]
    print(f"{t:6s} {len(P[t]):3d}",
          " ".join(f"{x:4d}" for x in n))

# 값마다 출처와 기준일이 붙어 있는가
bad = [p["name"] for p in allp for x in p["live"].values()
       if not (x.get("source") and x.get("as_of"))]
print("\n출처·기준일 없는 숫자:", len(bad))
print("기준일:", sorted({x["as_of"] for p in allp
                       for x in p["live"].values()}))

# 두 유형에 함께 실린 상품
print("\n국채·MMF 상품")
for p in P["tsy"]:
    m = p["live"].get("mcap", {}).get("v")
    s = f"${m:,.1f}M" if m is not None else "실시간 값 없음"
    print("  ", p["name"].split(" (")[0], s,
          LAB[p["vf"]["code"]])
got = sum(p["live"]["mcap"]["v"] for p in P["tsy"]
          if "mcap" in p["live"])
print(f"시총 합 ${got/1000:.2f}B / 유형 규모 $14.09B")
first = lambda n: n.split(" ")[0]
a = {first(p["name"]) for p in P["tsy"]}
b = {first(p["name"]) for p in P["yield"]}
print("국채·MMF와 수익형에 함께 있는 상품:", a & b)
