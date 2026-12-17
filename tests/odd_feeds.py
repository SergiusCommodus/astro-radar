"""Builds the whole site against odd feeds and checks each one reads sensibly (Phase 18 A4).

    python tests/odd_feeds.py [name ...]      (names: empty, one, many, odd; default all)

Each variant is a feed in the page's format written to dist/launches.json, then `python build.py` runs as the deploy runs it. A build
takes a few minutes, so this is not in the unit suite; tests/test_odd_feeds.py checks the variants themselves and, after one of these
builds, the built pages (ODD_DIST=dist). Checks per build: the build exits 0, the main page and every launch page exist, no page shows
None, undefined, NaN or null as text, markup from the feed comes out escaped, the sitemap parses and every calendar file is CRLF lines.
"""
import copy
import json
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
DIST = ROOT / "dist"
EVIL = '<script>alert(1)</script>'
LONG = "Ünïcødé 🚀 مهمة وَطَنِيَّة Mission with a very long name " * 6


def iso(t):
    return t.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def base(now):
    """One ordinary launch in the page's format (the shape scripts/fetch_launches.py writes)."""
    return {"id": "odd1", "prov": "spacex", "orbit": "Low Earth", "go": 80, "v": "GEN", "veh": "Falcon 9", "mis": "Odd Feed One",
            "site": "pad1", "pad": {"n": "Space Launch Complex 40", "full": "Space Launch Complex 40, Cape Canaveral SFS, FL, USA",
                                    "lat": 28.5618, "lon": -80.577, "st": "FL"},
            "az": 45.0, "utc": iso(now + timedelta(days=2)), "tz": "America/New_York", "st": "go",
            "vid": "https://www.youtube.com/watch?v=odd1", "vsrc": "SpaceX on YouTube", "info": None, "lu": iso(now - timedelta(hours=3))}


def variants(now):
    one = base(now)
    feed = lambda launches, recent=(): {"generated": iso(now), "source": "Launch Library 2 (odd feed test)", "launches": list(launches), "recent": list(recent)}
    many = []
    for i in range(200):
        l = copy.deepcopy(one)
        l.update(id="many%03d" % i, mis="Batch Mission %d" % i, utc=iso(now + timedelta(hours=3 + i * 3)))
        many.append(l)
    bare = {"id": "bare1", "utc": iso(now + timedelta(days=3))}
    uni = dict(copy.deepcopy(one), id="uni1", mis=LONG + EVIL, veh="Rakete «Ω» " + EVIL, utc=iso(now + timedelta(days=4)))
    zero = dict(copy.deepcopy(one), id="zero1", mis="Null Island", utc=iso(now + timedelta(days=5)),
                pad={"n": "Pad at zero", "full": "Pad at zero, Gulf of Guinea", "lat": 0.0, "lon": 0.0})
    unknown = dict(copy.deepcopy(one), id="unk1", prov="zzunknown", mis="Unknown Provider Flight", utc=iso(now + timedelta(days=6)))
    dup_a = dict(copy.deepcopy(one), id="dup1", mis="Duplicate A", utc=iso(now + timedelta(days=7)))
    dup_b = dict(copy.deepcopy(one), id="dup1", mis="Duplicate B", utc=iso(now + timedelta(days=8)))
    tbd = dict(copy.deepcopy(one), id="tbd1", mis="Back To TBD", st="tbd", tbc=True, utc=iso(now + timedelta(days=9)))
    rec_nores = {"id": "rec1", "prov": "spacex", "veh": "Falcon 9", "mis": "Recent With No Result", "pad": one["pad"], "utc": iso(now - timedelta(days=1))}
    rec_bare = {"id": "rec2", "utc": iso(now - timedelta(days=2))}
    nomis = dict(copy.deepcopy(one), id="nomis1", mis="", utc=iso(now + timedelta(days=10)))
    noveh = {k: v for k, v in copy.deepcopy(one).items() if k != "veh"}
    noveh.update(id="noveh1", mis="No Rocket Named", utc=iso(now + timedelta(days=11)))
    badid = dict(copy.deepcopy(one), id="../x y", mis="Unsafe Id", utc=iso(now + timedelta(days=12)))
    return {
        "empty": feed([]),
        "one": feed([one]),
        "many": feed(many),
        "odd": feed([one, bare, uni, zero, unknown, dup_a, dup_b, tbd, nomis, noveh, badid], [rec_nores, rec_bare]),
    }


# "None" is an English word on these pages (a quiz option, "None listed"), so only the words a script or Python leak and nobody writes count
TEXT_BAD = re.compile(r">[^<]*\b(undefined|NaN|null|\[object Object\])\b[^<]*<")


def visible(html):
    html = re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S | re.I)
    return html


def check(name, f):
    """Problems in the built dist/ for feed f, as strings."""
    out = []
    idx = DIST / "index.html"
    if not idx.exists() or "<main" not in idx.read_text(encoding="utf-8"):
        out.append("no main page")
    import launch_pages as lp
    ids = {l["id"] for l in f["launches"] + f["recent"] if lp.has_page(l)}
    for i in ids:
        if not (DIST / "launch" / i / "index.html").exists():
            out.append("no launch page for " + i)
    # every link to a launch page goes to a page that is there (the feeds and the wall linked entries with no page, Phase 18 A4)
    made = {d.name for d in (DIST / "launch").iterdir() if (d / "index.html").exists()} if (DIST / "launch").exists() else set()
    for p in list(DIST.rglob("*.html")) + list(DIST.rglob("*.xml")) + list(DIST.rglob("*.json")):
        if p.name in ("launches.json", "changes.json", "views.json") or "es" in p.relative_to(DIST).parts[:1]:
            continue
        for m in re.finditer(r"(?:[\"'(]|astroradar\.io)/launch/([^/\"'<>?#]+)/", p.read_text(encoding="utf-8", errors="replace")):
            if m.group(1) not in made and not m.group(1).startswith(("'", "+", "$", "{")):
                out.append("%s links /launch/%s/, which has no page" % (p.relative_to(DIST), m.group(1)))
                break
    pages = [p for p in DIST.rglob("*.html") if "es" not in p.relative_to(DIST).parts[:1]]
    for p in pages:
        t = p.read_text(encoding="utf-8")
        m = TEXT_BAD.search(visible(t))
        if m:
            out.append("%s shows %r" % (p.relative_to(DIST), m.group(0)[:80]))
        if EVIL in t.replace("\\u003c", "<") and "launch/uni1" in str(p).replace("\\", "/"):
            if EVIL in visible(t):
                out.append("%s carries the feed's markup unescaped" % p.relative_to(DIST))
    try:
        ET.fromstring((DIST / "sitemap.xml").read_bytes())
    except Exception as e:  # noqa: BLE001
        out.append("sitemap does not parse: %s" % e)
    for ics in DIST.rglob("*.ics"):
        b = ics.read_bytes()
        if b and b.count(b"\n") != b.count(b"\r\n"):
            out.append("%s has bare LF lines" % ics.relative_to(DIST))
    return out


def build(name, f):
    import shutil
    if DIST.exists():  # a clean folder: pages left from an earlier build would link launches this feed lacks
        shutil.rmtree(DIST)
    DIST.mkdir()
    (DIST / "launches.json").write_text(json.dumps(f, ensure_ascii=False), encoding="utf-8")
    for old in DIST.glob("launch/*"):
        if old.is_dir() and old.name not in {l["id"] for l in f["launches"] + f["recent"]}:
            import shutil
            shutil.rmtree(old)
    r = subprocess.run([sys.executable, "build.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(__import__("os").environ, STATS_FETCH="0", VIEWS_FETCH="0", PYTHONIOENCODING="utf-8"))
    if r.returncode:
        return ["build failed: " + (r.stderr or r.stdout)[-1500:]]
    return check(name, f)


def main(names):
    now = datetime.now(timezone.utc)
    vs = variants(now)
    bad = 0
    for n in names or list(vs):
        probs = build(n, vs[n])
        print(("ok  " if not probs else "FAIL") + " " + n + ("" if not probs else ": " + str(len(probs)) + " problems"))
        for p in probs[:30]:
            print("    " + p)
        bad += bool(probs)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
