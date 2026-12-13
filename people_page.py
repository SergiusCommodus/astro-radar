"""Who is in space (Phase 10 M3): a section on Space now (/live/) listing the people in space right now, from Launch Library 2's astronaut records.

data/people.json is made by scripts/fetch_people.py (one Launch Library request) and refreshed by the deploy's build (refresh below; the checks set
STATS_FETCH=0 and use the saved record). Each person: name, agency, the mission they flew up on, days since that liftoff and the career total Launch
Library keeps, and a link to an official biography only when the page answered when the record was made. It is Launch Library's list: a crew it
has not updated is not here, and the section says so. No hyphens in copy."""
import html
import json
import os
import pathlib
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent
e = html.escape


def load(path=None):
    p = pathlib.Path(path) if path else ROOT / "data/people.json"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d.get("people"), list) and d["people"] else None
    except (OSError, ValueError):
        return None


def _t(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def refresh(now, path=None):
    """a fresh record in the deploy (GitHub Actions, not in the checks, or PEOPLE_FETCH=1); a failure keeps the saved one"""
    old = load(path)
    on = os.environ.get("PEOPLE_FETCH") == "1" or (os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("STATS_FETCH") != "0" and os.environ.get("PEOPLE_FETCH") != "0")
    if not on:
        return old
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import fetch_people
        raw = json.loads(fetch_people.get(fetch_people.API).decode("utf-8"))
        people = fetch_people.people_from(raw, fetch_people.head_ok)
        if not people:
            raise ValueError("Launch Library lists nobody in space")
        return {"fetched": now.strftime("%Y-%m-%dT%H:%MZ"), "source": "Launch Library 2", "people": people}
    except Exception as ex:
        print(f"::warning title=Who is in space::the refresh failed, the saved record is used: {str(ex)[:200]}")
        return old


def days(since, now):
    return max(0, int((now - _t(since)).total_seconds() // 86400))


def plural(n, w):
    return f"{n} {w}" + ("" if n == 1 else "s")


def person(p, now):
    name = f'<a href="{e(p["bio"], quote=True)}" rel="noopener">{e(p["name"])}</a>' if p.get("bio") else e(p["name"])
    tot = f"<span>, {plural(p['total_days'], 'day')} in space in total</span>" if p.get("total_days") else ""
    return f'<li><span class="pp-n">{name}</span> <span class="pp-a">{e(p["agency"])}</span><span class="pp-d"><span>{plural(days(p["since"], now), "day")} in space on this flight</span>{tot}</span></li>'


def section(d, now):
    if not d:
        return ""
    flights = {}
    for p in d["people"]:
        flights.setdefault(p["flight"] or "Flight not named", []).append(p)
    parts = "".join(f'<section class="pp-f"><h3>{e(f)}</h3><ul class="pp-l">{"".join(person(p, now) for p in ps)}</ul></section>' for f, ps in sorted(flights.items()))
    n = len(d["people"])
    return ('<section class="pp" id="people"><h2>Who is in space now</h2>'
            f'<p class="pp-sum">{plural(n, "person").replace("persons", "people")} in space right now, by the flight they went up on.</p>{parts}'
            f'<p class="muted pp-src"><span>Source:</span> <a href="https://thespacedevs.com/llapi" rel="noopener">Launch Library 2</a>, <span>as of</span> '
            f'<time datetime="{_t(d["fetched"]):%Y-%m-%dT%H:%MZ}" data-local="dt">{_t(d["fetched"]):%B} {_t(d["fetched"]).day}, {_t(d["fetched"]):%H:%M} UTC</time>. '
            '<span>It lists the people its editors have marked as in space; a crew it has not updated yet is not here. Days count from liftoff. '
            'A name links to an official biography only where the agency\'s page was found.</span></p></section>\n')


CSS = """
/* Who is in space now (people_page.py) */
.pp{margin:28px 0;max-width:760px}.pp h2{margin:0 0 6px}.pp-sum{margin:0 0 8px}.pp-f{border-top:1px solid var(--line);padding:12px 0}.pp-f h3{margin:0 0 6px;font-size:18px}
.pp-n a{display:inline-flex;align-items:center;min-height:44px}.pp-l{list-style:none;margin:0;padding:0;display:grid;gap:8px}.pp-n{font-weight:600}.pp-a{color:var(--fg-2);margin-left:8px}.pp-d{display:block;color:var(--fg-2);font-size:14px}
"""

ES_STATIC = {
    "Who is in space now": "Quién está en el espacio ahora",
    "Flight not named": "Vuelo sin nombre",
    "Source:": "Fuente:", "Launch Library 2": "Launch Library 2", "as of": "a las",
    "It lists the people its editors have marked as in space; a crew it has not updated yet is not here. Days count from liftoff. A name links to an official biography only where the agency's page was found.":
        "Lista a las personas que sus editores han marcado como en el espacio; una tripulación que aún no ha actualizado no aparece aquí. Los días cuentan desde el despegue. Un nombre enlaza a una biografía oficial solo cuando se encontró la página de la agencia.",
}
ES_PATTERNS = [
    ["^(?P<n>\\d+) (?:person|people) in space right now, by the flight they went up on\\.$", "{n} personas en el espacio ahora mismo, por el vuelo en el que subieron."],
    ["^1 day in space on this flight$", "1 día en el espacio en este vuelo"],
    ["^(?P<d>\\d+) days in space on this flight$", "{d} días en el espacio en este vuelo"],
    ["^, 1 day in space in total$", ", 1 día en total"],
    ["^, (?P<d>\\d+) days in space in total$", ", {d} días en total"],
]


def es_table(d=None):
    d = d or load() or {"people": [], "fetched": "2026-01-01T00:00Z"}
    t = _t(d["fetched"])
    months = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
    st = dict(ES_STATIC)
    for p in d["people"]:
        for k in (p["name"], p["agency"], p["flight"]):
            if k:
                st.setdefault(k, k)
    st[f"{t:%B} {t.day}, {t:%H:%M} UTC"] = f"{t.day} de {months[t.month - 1]}, {t:%H:%M} UTC"
    return {"_note": "Who is in space now (people_page.py --es makes this file). Static: text the build translates and no script writes.", "static": st, "exact": {}, "patterns": ES_PATTERNS}


if __name__ == "__main__":
    if "--es" in sys.argv:
        (ROOT / "data/es/82-people.json").write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
