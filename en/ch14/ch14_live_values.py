# Count the number cells actually filled in the representative product data.
import json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output"
          " files in ch14/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads((ROOT / "data" / "products.json")
               .read_text(encoding="utf-8"))
P = {k: v["products"] for k, v in D["types"].items()}
KEYS = ("price", "mcap", "tvl", "apy")
allp = [p for ps in P.values() for p in ps]
print("collected:", D["built"], "errors:", D["errors"])
print(f"types {len(P)}, products {len(allp)},"
      f" numbers {sum(len(p['live']) for p in allp)}")
print("by cell:", {k: sum(k in p["live"] for p in allp)
               for k in KEYS})
print("products with no number at all:",
      sum(not p["live"] for p in allp))
LAB = {"ok": "Verified", "fix": "Correction applied", "unk": "Partly unconfirmed"}
print("cross-check status:", dict(Counter(
    LAB[p["vf"]["code"]] for p in allp if p.get("vf"))))

# the seven types of Chapter 14
SEVEN = ["tsy", "dep", "stb", "yield", "eq", "bond", "wal"]
print("\ntype  prods price mcap  TVL  APY")
for t in SEVEN:
    n = [sum(k in p["live"] for p in P[t]) for k in KEYS]
    print(f"{t:6s} {len(P[t]):3d}",
          " ".join(f"{x:4d}" for x in n))

# does every value carry a source and an as-of date
bad = [p["name"] for p in allp for x in p["live"].values()
       if not (x.get("source") and x.get("as_of"))]
print("\nnumbers without source or as-of date:", len(bad))
print("as-of dates:", sorted({x["as_of"] for p in allp
                       for x in p["live"].values()}))

# products listed under two types
print("\nTreasury and MMF products")
for p in P["tsy"]:
    m = p["live"].get("mcap", {}).get("v")
    s = f"${m:,.1f}M" if m is not None else "No live value"
    print("  ", p["name"].split(" (")[0], s,
          LAB[p["vf"]["code"]])
got = sum(p["live"]["mcap"]["v"] for p in P["tsy"]
          if "mcap" in p["live"])
print(f"sum of market caps ${got/1000:.2f}B / type size $14.09B")
first = lambda n: n.split(" ")[0]
a = {first(p["name"]) for p in P["tsy"]}
b = {first(p["name"]) for p in P["yield"]}
print("products in both Treasury/MMF and yield-bearing:", a & b)
