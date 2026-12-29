# Ch 11: are the expression that sets the status word and the band table of the drawing the same at every slider step?
import json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch11/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language
tok = (APP / "token.js").read_text(encoding="utf-8")
ana = (APP / "analysis2.js").read_text(encoding="utf-8")

# Cut the status expression and the band table out of the screen code and hand them to node
state = re.search(r"\$\{(Math\.abs\(dev\)<0\.3\?.*?Large deviation</span>')\}", tok).group(1)
zones = re.search(r"const zones=(\[\[.*?\]\]);", ana).group(1)
js = f"""
const zones = {zones}, out = [];
for (let k = -50; k <= 10; k++) {{
  const dev = k / 10, text = ({state}).replace(/<[^>]+>/g, '');
  const hit = zones.filter(z => dev >= z[0] && dev <= z[1]).map(z => z[3]);
  out.push([dev, text, hit]);
}}
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", js], capture_output=True, encoding="utf-8", check=True)
rows = json.loads(r.stdout)

print(f"{len(rows)} slider steps")
print("  by status word:", dict(Counter(t for _, t, _ in rows)))
one = [x for x in rows if len(x[2]) == 1]
edge = [x for x in rows if len(x[2]) > 1]
print(f"  steps with exactly one band: {len(one)}, of which the word differs: "
      f"{sum(t != h[0] for _, t, h in one)}")
print("  Steps that fall on the border of two bands:")
for d, t, h in edge:
    print(f"    {d:+.1f}%  word '{t}'  drawing {' | '.join(h)}")

# the 'assumed price' box on the same screen has different borders
rep = (APP / "dyn_rep.js").read_text(encoding="utf-8")
label = re.search(r"\$\{(Math\.abs\(dev\)<0\.5\?.*?Off peg</span>'\))\}", rep).group(1)
js2 = f"""
const f = dev => ({state}).replace(/<[^>]+>/g, '');
const g = dev => ({label}).replace(/<[^>]+>/g, '');
const prices = [1, 0.997, 0.996, 0.995, 0.985, 0.982, 0.98, 0.95, 0.9];
console.log(JSON.stringify(prices.map(p => [p, f((p - 1) * 100), g((p - 1) * 100)])));
"""
r = subprocess.run(["node", "-e", js2], capture_output=True, encoding="utf-8", check=True)
print()
print("Same price, two name tags (deviation slider / assumed-price box)")
for p, a, b in json.loads(r.stdout):
    print(f"  {p:.3f} USD {(p - 1) * 100:+6.1f}%  {a} / {b}")
