# Recompute the summary line after adding one change record, using the real type names.
import json, os, re, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch17/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
src = (APP / "panels_dyn.js").read_text(encoding="utf-8")
block = src[src.index("log:["):src.index("],logF:")]
log = [dict(d=d, t=t, c=c, s=s, mine=False)
       for d, t, c, s in re.findall(r"\{d:'(.*?)',t:'(.*?)',c:'(.*?)',s:'(.*?)',mine:false\}", block)]
types = re.findall(r"^\{id:'\w+',n:'(.*?)'", (APP / "types_data.js").read_text(encoding="utf-8"), re.M)
# Turn names and statuses into the English screen's strings.
TR = json.loads((APP.parent / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
log = [{k: TR.get(v, v) if isinstance(v, str) else v for k, v in x.items()} for x in log]
types = [TR[n] for n in types]


def summary(rows):
    """drawLog's summary line: only subject names identical to the letter are grouped."""
    cnt, mine = Counter(x["t"] for x in rows), sum(x["mine"] for x in rows)
    return f"Total {len(rows)} · added by me {mine} | " + " | ".join(f"{k} {n}" for k, n in cnt.items())


def add(rows, typ, text, status="Not cross-checked", clock="Fri 15:00"):
    """#dlAdd: empty text is not added; otherwise the record goes to the front."""
    if not text.strip():
        return rows
    return [dict(d=clock, t=typ, c=text.strip(), s=status, mine=True)] + rows


def tone(s):
    """Color of the source-status tag: ok if verified, otherwise warn."""
    return "ok" if s.startswith("Verified") or "(Verified)" in s else "warn"


print("Start     ", summary(log))
print("Empty text", summary(add(log, types[0], "   ")))
after = add(log, types[0], "Minimum amount $5,000 → $1,000 (fake practice record)")
print("After add ", summary(after))
print("First type in the list:", types[0], "/ name in first records:", log[1]["t"])
print("Tag colors:", [(x["s"], tone(x["s"])) for x in after])
print("Option 'Verified (source)':", tone("Verified (source)"), "/ 'Not cross-checked':", tone("Not cross-checked"))

alias = {log[1]["t"]: types[0]}          # alias table joining two names
print("With alias", summary([dict(x, t=alias.get(x["t"], x["t"])) for x in after]))
known = [x["t"] for x in log if x["t"] in types]
print(f"Of {len(log)} first records, {len(known)} match a type name to the letter: {known}")
