"""Launch day candidates (Phase 19 C2): the Florida launches in the coming 45 days that the site's own model rates Yes or Likely from
Miami (ZIP 33196) with the sun down at liftoff (night or twilight there), for picking the public launch day. Writes docs/LAUNCH-CANDIDATES.md.

python scripts/launch_candidates.py                 # the live feed, https://astroradar.io/launches.json
python scripts/launch_candidates.py --feed f.json   # a saved feed (tests)

The verdict is scripts/city_view.cjs (src/model.js, ORB.lookUp) with clouds not counted, the same as the city pages; the sun is ORB.sunEl.
The feed holds launches 30 days ahead, so the 45 day window is as far as the feed reaches. Every line is an estimate that moves with the feed."""
import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
ZIP = "33196"
DAYS = 45
KEEP = ("Yes", "Likely")
ET = ZoneInfo("America/New_York")
SUN_DOWN = -0.833   # degrees: the sun's top edge under the horizon (sunset), so twilight counts and daylight does not


def place():
    raw = json.loads((ROOT / "data/zipdata.json").read_text(encoding="utf-8"))
    i = next(k for k in range(len(raw["a"])) if raw["z"][k * 5:k * 5 + 5] == ZIP)
    return {"key": ZIP, "lat": raw["a"][i] / 100, "lon": raw["o"][i] / 100}


def node_json(script, payload, code=None):
    node = shutil.which("node")
    if not node:
        raise SystemExit("needs node (the site's model is JavaScript)")
    cmd = [node, "-e", code] if code else [node, str(script)]
    r = subprocess.run(cmd, input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", timeout=180, cwd=str(ROOT))
    if r.returncode:
        raise SystemExit(r.stderr[-400:])
    return json.loads(r.stdout or "{}")


SUN = ("const O=require('./src/model.js');let s='';process.stdin.on('data',d=>s+=d);process.stdin.on('end',()=>{const i=JSON.parse(s),o={};"
       "for(const [id,t] of Object.entries(i.at))o[id]=O.sunEl(i.lat,i.lon,new Date(t));process.stdout.write(JSON.stringify(o))})")


def pick(feed, now, views, suns):
    """(launch, verdict, sun) for each Florida launch in the window rated Yes or Likely with the sun down, soonest first"""
    out = []
    for f in feed.get("launches") or []:
        try:
            t = datetime.fromisoformat(str(f.get("utc")).replace("Z", "+00:00"))
        except ValueError:
            continue
        if t.tzinfo is None:   # the feed writes UTC; a time with no zone is read as UTC rather than failing the comparison
            t = t.replace(tzinfo=timezone.utc)
        if ((f.get("pad") or {}).get("st") != "FL") or not (now <= t <= now + timedelta(days=DAYS)):
            continue
        v = (views.get(f.get("id")) or {}).get(ZIP)
        sun = suns.get(f.get("id"))
        if v and v.get("level") in KEEP and sun is not None and sun < SUN_DOWN:
            out.append((t, f, v, sun))
    out.sort(key=lambda r: r[0])
    return out


def markdown(rows, feed, now):
    import launch_pages as lp
    gen = feed.get("generated") or "unknown"
    lines = ["# Launch day candidates", "",
             f"Made {now.strftime('%d %B %Y %H:%M')} UTC by `python scripts/launch_candidates.py` from the feed of {gen}.",
             f"Florida launches in the next {DAYS} days (the feed reaches about 30) that the site's own model rates **Yes** or **Likely** from Miami",
             f"(ZIP {ZIP}) with the sun down at liftoff there. **Estimates that move**: launch times slip and scrub, clouds are not counted,",
             "and the verdict is the model's, never a promise. A launch whose time is still to be confirmed is never rated above Maybe,",
             "so it shows here only once its time is set. Run the script again the week before choosing a day.", ""]
    if not rows:
        lines += ["None right now: no Florida launch in the window is rated Yes or Likely from Miami at night or in twilight.", ""]
        return "\n".join(lines)
    lines += ["| Day (Eastern) | Liftoff | Launch | Rocket and pad | From Miami | Where to look | Status |", "|---|---|---|---|---|---|---|"]
    for t, f, v, sun in rows:
        lt = t.astimezone(ET)
        look = f"{v.get('dir') or ''}, {round(v['el'])} degrees up".strip(", ") if v.get("el") is not None else (v.get("dir") or "")
        st = {"go": "Go", "tbd": "Time to be confirmed", "hold": "Hold"}.get(f.get("st"), f.get("st") or "")
        dark = "twilight" if sun > -18 else "night"   # astronomical twilight ends with the sun 18 degrees down
        lines.append(f"| {lt.strftime('%a %d %b %Y')} | {lt.strftime('%I:%M %p').lstrip('0')} {lt.tzname()} ({dark}) | "
                     f"[{lp.page_title(f)}](https://astroradar.io/launch/{f['id']}/) | {f.get('veh') or ''}, {(f.get('pad') or {}).get('n') or ''} | "
                     f"**{v['level']}** | {look} | {st} |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed", help="a saved launches.json instead of the live one")
    ap.add_argument("--now", help="ISO time to count from (tests)")
    ap.add_argument("--out", default=str(ROOT / "docs/LAUNCH-CANDIDATES.md"))
    a = ap.parse_args(argv)
    if a.feed:
        feed = json.loads(Path(a.feed).read_text(encoding="utf-8"))
    else:
        req = urllib.request.Request("https://astroradar.io/launches.json", headers={"User-Agent": "astro-radar-candidates"})
        with urllib.request.urlopen(req, timeout=30) as r:
            feed = json.loads(r.read().decode("utf-8"))
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    p = place()
    fl = [f for f in feed.get("launches") or [] if (f.get("pad") or {}).get("st") == "FL"]
    views = node_json(ROOT / "scripts/city_view.cjs", {"cities": [p], "launches": fl})
    suns = node_json(None, {"lat": p["lat"], "lon": p["lon"], "at": {f["id"]: f["utc"] for f in fl if f.get("id") and f.get("utc")}}, SUN)
    rows = pick(feed, now, views, suns)
    Path(a.out).write_text(markdown(rows, feed, now), encoding="utf-8")
    print(f"{a.out}: {len(rows)} candidates of {len(fl)} Florida launches")


if __name__ == "__main__":
    main()
