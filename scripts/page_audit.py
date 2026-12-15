"""Page audit (Phase 16 A1, docs/PAGE_AUDIT.md): count every kind of built page, how many a search engine may index, and why the rest may not.
python3 scripts/page_audit.py [dist]   (after a build; standard library only)"""
import collections
import re
import sys
from pathlib import Path

d = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
sm = (d / "sitemap.xml").read_text(encoding="utf-8") if (d / "sitemap.xml").exists() else ""
locs = set(re.findall(r"<loc>https://astroradar.io/(.*?)</loc>", sm))


def kind(rel):
    p = [x for x in rel.split("/") if x]
    es = bool(p) and p[0] == "es"
    q = p[1:] if es else p
    if not q:
        k = "home"
    elif q[0] == "archive":
        k = "archive/" + ("index" if len(q) < 2 else "month" if re.fullmatch(r"\d{4}-\d{2}", q[1]) else "launch")
    elif q[0] == "academy":
        k = "academy/" + ("home" if len(q) < 2 else q[1] if q[1] in ("course", "glossary", "flashcards") else "lesson")
    elif q[0] in ("launch", "pad", "rocket", "provider", "see", "sky") and len(q) > 1:
        k = q[0] + "/page"
    else:
        k = q[0]
    return ("es " if es else "") + k


rows = collections.defaultdict(lambda: [0, 0, 0])   # pages, noindex, in the sitemap
for p in d.rglob("index.html"):
    rel = p.parent.relative_to(d).as_posix()
    rel = "" if rel == "." else rel + "/"
    t = p.read_text(encoding="utf-8", errors="ignore")
    r = rows[kind(rel)]
    r[0] += 1
    if re.search(r'<meta name="robots" content="[^"]*noindex', t):
        r[1] += 1
    if rel in locs:
        r[2] += 1
print(f"{'kind':26} {'pages':>6} {'noindex':>8} {'in sitemap':>11}")
for k, (n, ni, sm_) in sorted(rows.items()):
    print(f"{k:26} {n:6} {ni:8} {sm_:11}")
tot = [sum(r[i] for r in rows.values()) for i in range(3)]
print(f"{'all':26} {tot[0]:6} {tot[1]:8} {tot[2]:11}   (sitemap addresses: {len(locs)})")
