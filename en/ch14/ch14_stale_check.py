# Match the promise in the header comment against the actual code.
# 'A failed call keeps the previous file's value' -> is prev ever used?
import ast, json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output"
          " files in ch14/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def uses(rel, name):
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    out = {"write": [], "read": []}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id == name:
            k = "write" if isinstance(n.ctx, ast.Store) \
                else "read"
            out[k].append(n.lineno)
    return out

for f in ("pipeline/build_products.py",
          "pipeline/build_data.py"):
    src = (ROOT / f).read_text(encoding="utf-8")
    print(f, "prev", uses(f, "prev"),
          "| word 'stale':", len(re.findall("stale", src)))

# imitate a failed call (made-up previous value)
prev = {"BUIDL": {"price": {"v": 1.0, "as_of": "earlier day"}}}
def now_rule(name, resp):            # the current code
    return {"price": resp[name]} if name in resp else {}
def keep_rule(name, resp, failed):   # the promise in the comment
    if name in resp:
        return {"price": resp[name]}
    if failed and name in prev:
        return {k: dict(v, stale=True)
                for k, v in prev[name].items()}
    return {}
print("\nWhen the call fails")
print("  current code:", now_rule("BUIDL", {}))
print("  as promised:", keep_rule("BUIDL", {}, True))
print("When the call worked but the item is not in the response")
print("  as promised:", keep_rule("BUIDL", {}, False))

# as-of date and bars of the browser 'reload' button
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language
ui = (APP / "types_ui.js").read_text(encoding="utf-8")
L = ui.split("\n")
has = lambda no, s: s in L[no - 1]
print("\nreload as-of date is the browser's date:",
      has(85, "new Date().toISOString()"))
print("reads the response's update time (last_updated_at):",
      "c.last_updated_at" in ui)
print("bars read the newly received values (PROD.live):",
      has(91, "PROD.live"))
