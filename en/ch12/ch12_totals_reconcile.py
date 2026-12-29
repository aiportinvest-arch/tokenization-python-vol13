# Ch 12: put the various 'totals' on screen side by side and split where the 90-day decline came from.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch12/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
H, T = load("history.json"), load("token.json")["items"]
total = [v for _, v in H["total"]]
end = lambda g: {k: s[-1][1] for k, s in H[g].items()}
beg = lambda g: {k: s[0][1] for k, s in H[g].items()}

print("Totals for the same day ($B). H = history.json, T = token.json")
sums = {
    "sum of the coin list (T)": T["stable.total_usd_b"]["v"],
    "end of total series (H)": total[-1],
    "sum of top 12 chains (T)": sum(v for _, v in T["stable.chains"]["v"]),
    "sum of top 8 chains (H)": sum(end("chains").values()),
    "sum of top 5 coins (H)": sum(end("coins").values()),
}
for k, v in sums.items():
    print(f"  {v:7.2f}  {v / total[-1]:6.1%} of H total  {k}")

print()
print("Share of Ethereum+Tron, by denominator")
et = end("chains")["Ethereum"] + end("chains")["Tron"]
for name, d in (("sum of 8 chains", sums["sum of top 8 chains (H)"]), ("total series", total[-1])):
    print(f"  {name:<8} {et / d:.1%}")
c12 = dict(T["stable.chains"]["v"])
print(f"  sum of 12 chains (token.json) {(c12['Ethereum'] + c12['Tron']) / sum(c12.values()):.1%}")

print()
print("Same chain in the two files")
for k, v in end("chains").items():
    print(f"  {k:<14} {c12[k]:7.2f}  {v:7.2f}  {(v / c12[k] - 1):+.1%}")

print()
drop = total[-1] - total[0]
print(f"Splitting the 90-day change of {drop:+.2f}B")
for g, title in (("coins", "coin"), ("chains", "chain")):
    a, b = beg(g), end(g)
    parts = sorted(((b[k] - a[k], k) for k in b))
    for d, k in parts:
        print(f"  {title} {k:<14} {d:+7.2f}  {d / drop:6.1%} of total")
    rest = drop - sum(d for d, _ in parts)
    print(f"  {title} others{'':<8} {rest:+7.2f}  {rest / drop:6.1%} of total")

peak = max(total)
print()
print(f"peak {H['total'][total.index(peak)][0]} {peak:.1f}B, the end value is {total[-1] / peak - 1:+.2%} from it")
