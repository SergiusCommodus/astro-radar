"""The Statistics page's record refreshes itself at build time (Part D), inside Launch Library's free limit.

scripts/fetch_history.py makes at most 11 requests; the deploy's feed fetch makes one or two more in the same run, so a refresh fits inside
the free limit of 15 an hour only when it is rare. So: the build publishes the record it used at /history/stats.json and, in GitHub Actions
(or with STATS_FETCH=1), reads that published copy back to know its age; only when the newest copy (committed or published) is over 7 days
old does it fetch a new one, at most once a week. A failed fetch (a 429 from a runner whose shared address used the limit, the network)
keeps the last copy, with a ::warning on the run's page. In the first days of a year, a record of the new year with fewer than 10 flown
launches does not replace last year's full one. STATS_FETCH=0 turns all of it off; locally it is off unless asked for.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
COMMITTED = ROOT / "data/history/stats.json"
LIVE = "https://astroradar.io/history/stats.json"
MAX_AGE = timedelta(days=7)
FLOWN = ("success", "failure", "partial")


def _when(d):
    try:
        return datetime.fromisoformat(str(d.get("fetched")).replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError):
        return None


def _ok(d):
    return isinstance(d, dict) and isinstance(d.get("launches"), list) and _when(d) is not None and isinstance(d.get("year"), int)


def _read(p):
    try:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        return d if _ok(d) else None
    except (OSError, ValueError):
        return None


def _live():
    try:
        req = urllib.request.Request(LIVE, headers={"User-Agent": "AstroRadar/1.0 (+https://astroradar.io/data/)"})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode("utf-8"))
        return d if _ok(d) else None
    except Exception:
        return None


def _fetch(out):
    r = subprocess.run([sys.executable, str(ROOT / "scripts/fetch_history.py"), "--out", str(out)], capture_output=True, text=True, timeout=600)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout or "no output").strip().splitlines()[-1][:300])
    return _read(out)


def flown(d):
    return sum(1 for x in d.get("launches") or [] if x.get("status") in FLOWN)


def better(new, old):
    """a new record replaces the old one unless it is a new year's that has barely started"""
    if not new:
        return False
    if not old or new["year"] <= old["year"]:
        return True
    return flown(new) >= 10


def record(dist, now=None, fetch=None, live=_live, run=_fetch, log=print):
    """the record the Statistics page is built from: its path (dist/history/stats.json, also published there), or None with no record"""
    now = now or datetime.now(timezone.utc)
    if fetch is None:
        fetch = os.environ.get("STATS_FETCH", "1" if os.environ.get("GITHUB_ACTIONS") == "true" else "0") != "0"
    best = _read(COMMITTED)
    if fetch:
        pub = live()
        if _ok(pub) and (not best or _when(pub) > _when(best)) and better(pub, best):
            best = pub
    out = Path(dist) / "history" / "stats.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    if fetch and (not best or now - _when(best) > MAX_AGE):
        tmp = out.with_name("stats.new.json")
        try:
            new = run(tmp)
            if not _ok(new):
                raise RuntimeError("the new record is not readable")
            if better(new, best):
                best = new
                log(f"stats: fetched a new record from Launch Library ({flown(new)} flown launches in {new['year']})")
            else:
                log("stats: kept the last record (the new year has barely started)")
        except Exception as x:
            log(f"::warning::Statistics record not refreshed, the last copy is kept: {x}")
        finally:
            tmp.unlink(missing_ok=True)
    if not best:
        out.unlink(missing_ok=True)
        return None
    out.write_text(json.dumps(best, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return out
