# Rerun the bundling checks (build.py) that need no writing against the site source. Read only.
import json, os, re, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch19/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
cat = {l: load(f"i18n/{l}_static.json") for l in ("ko", "en", "es")}
problems, HAN = [], re.compile(r"[\uac00-\ud7a3]")


def check(name, found):
    problems.extend(found)
    print(f"{'pass' if not found else 'FAIL'}  {name}" + (f": {found[:3]}" if found else ""))


check(f"no missing translation keys (of {len(cat['ko'])} base keys)", [f"{l}:{k}" for l in ("en", "es") for k in cat["ko"] if k not in cat[l]])
check("no Korean left in English or Spanish", [f"{l}:{k}" for l in ("en", "es") for k, v in cat[l].items()
                       if HAN.search(v) and not re.match(r"^[·\s]*\ud55c\uad6d\uc5b4", v)])
check("no unfilled placeholders", [f"{l}:{k}" for l in cat for k, v in cat[l].items() if re.search(r"\{\{|\}\}", v)])
body = (ROOT / "app" / "body.tpl.html").read_text(encoding="utf-8")
used = set(re.findall(r"\{\{(s\.[0-9a-f]+)\}\}", body))
check(f"all {len(used)} keys used by the body template exist", sorted(used - set(cat["ko"])))
print(f"      keys the template does not use: {len(set(cat['ko']) - used)} (the build ignores them)")

app = sorted(re.findall(r'"(\w+\.js)"', re.search(r"APPJS = \[(.*?)\]", (ROOT / "build.py").read_text(encoding="utf-8")).group(1)))
bad = [f for f in app if subprocess.run(["node", "--check", str(ROOT / "app" / f)], capture_output=True).returncode]
check(f"JavaScript syntax, {len(app)} files", bad)
r = subprocess.run(["node", str(ROOT / "test" / "test_vectors.js")], capture_output=True, text=True, encoding="utf-8")
check("shared test " + r.stdout.strip().splitlines()[-1], [] if r.returncode == 0 else ["vectors"])
items = load("data/token.json")["items"]
check(f"as-of date and source on {len(items)} data items", [k for k, v in items.items() if not v.get("as_of") or not v.get("source")])
print("exit code would be", 1 if problems else 0)
