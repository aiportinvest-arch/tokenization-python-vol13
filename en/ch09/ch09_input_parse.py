# Ch 9: check with node what the parseFloat used by the input cell reads as a number.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "analysis2.js").read_text(encoding="utf-8")

# Cut two pieces of expression out of the screen code and use them as they are.
parse = re.search(r"y=(parseFloat\(fundYield\[k\]\))", src).group(1)
calc = re.search(r"const dd=(isNaN\(y\)\?null:y-sofr);", src).group(1)
print("Expressions cut out:", parse, "/", calc)

inputs = ["4.3", " 4.3 ", "4.3%", "4,3", "about 4.3", "", "-1", "430"]
js = f"""
const fundYield = {json.dumps(inputs)}, sofr = 3.92;
const out = fundYield.map((t, k) => {{ const y = {parse}; const dd = {calc};
  return dd === null ? 'Unconfirmed' : (dd >= 0 ? '+' : '') + dd.toFixed(2) + '%p'; }});
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", js], capture_output=True, encoding="utf-8", check=True)
shown = json.loads(r.stdout)
print()
print("Typed text    Gap shown on screen")
for t, s in zip(inputs, shown):
    print(f"  {t!r:<11} {s}")


def strict(text):
    """A stricter alternative: accept only if the whole text is a number between 0 and 100."""
    t = text.strip().rstrip("%").strip()
    if not re.fullmatch(r"\d+(\.\d+)?", t) or not 0 <= float(t) <= 100:
        return None
    return float(t)


print()
print("With strict reading")
for t in inputs:
    v = strict(t)
    print(f"  {t!r:<11} {'Unconfirmed' if v is None else f'{v - 3.92:+.2f}%p'}")
