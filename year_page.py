"""The year in launches (Phase 18 E1): /year/<year>/, every launch Launch Library 2's own record lists as flown in the record's year
(data/history/stats.json, the same record as /stats/), month by month with each launch named, then the busiest providers, rockets and pads.
Only countable records: a launch with a result of success, failure or partial failure. Every section says where its numbers come from.
/stats/ keeps the rates and the scrubs; this page is the list. Spanish: python year_page.py --es writes data/es/86-year.json."""
import html
import json
import pathlib

import stats_page as S

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape
MONTHS_ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
TOP = 10


def flown(d):
    return sorted((l for l in d.get("launches", []) if l.get("status") in S.FLOWN and str(l.get("net", "")).startswith(str(d["year"]))),
                  key=lambda l: l["net"])


def short(l):
    """the mission part of Launch Library's name (after the vehicle and its pipe), hyphens made spaces"""
    n = str(l.get("name") or "")
    return S.nice(n.split("|", 1)[1] if "|" in n else n)


def result(l):
    return {"Success": "Success", "Failure": "Failure", "Partial Failure": "Partial failure"}[l["status"]]


def body(d, have_month=lambda ym: False):
    y = d["year"]
    L = flown(d)
    ok = sum(l["status"] in S.OK for l in L)
    bad = sum(l["status"] == "Failure" for l in L)
    part = sum(l["status"] == "Partial Failure" for l in L)
    src = (f'<p class="muted">From Launch Library 2\'s own record (The Space Devs), fetched {e(S.day(d["fetched"]))}. Counted: launches with a result '
           "of success, failure or partial failure.</p>")
    out = [f'<p class="sub">Every launch of {y} that Launch Library 2 lists as flown, month by month.</p>',
           f'<p class="lvc-big">{S.num(len(L))} launches</p>',
           f"<p>{S.num(ok)} successful, {S.num(bad)} failed and {S.num(part)} partly failed.</p>", src]
    by = {}
    for l in L:
        by.setdefault(l["net"][:7], []).append(l)
    out.append("<h2>Month by month</h2>")
    out.append(S.columns([len(by.get(f"{y}-{m:02d}", [])) for m in range(1, 13)], [S.MONTHS[m - 1][:3] for m in range(1, 13)], f"Launches each month of {y}"))
    for ym in sorted(by):
        rows = by[ym]
        m = int(ym[5:])
        head = f'<a href="/archive/{ym}/">{S.MONTHS[m - 1]}</a>' if have_month(ym) else S.MONTHS[m - 1]
        items = "".join(
            f'<li><span class="t">{e(short(l))}</span><span>{e(S.nice(l.get("rocket")))} · {e(S.nice(l.get("provider")))} · {result(l)}</span></li>' for l in rows)
        out.append(f'<details class="fold"><summary><h3>{head}</h3> <span class="muted">{len(rows)} launches</span></summary><ul class="nl">{items}</ul></details>')
    for title, key in (("By provider", lambda l: S.nice(l.get("provider"))), ("By rocket", lambda l: S.nice(l.get("rocket"))), ("By pad", S.pad_label)):
        g = S.group(L, key)[:TOP]
        out.append(f"<h2>{title}</h2>" + S.bars([(k, v[0], False) for k, v in g], title))
    out.append('<p>Success rates, the states and how often countdowns were scrubbed are on <a href="/stats/">Launch statistics</a>.</p>')
    out.append(src)
    return "\n".join(out) + "\n"


def write_all(dist, ctx, page, path=None):
    d = S.load(path)
    if not d or not flown(d):
        return []
    y = d["year"]
    out = dist / "year" / str(y)
    out.mkdir(parents=True, exist_ok=True)
    desc = f"Every rocket launch of {y} that Launch Library 2 lists as flown, month by month, with the busiest providers, rockets and pads."
    have = lambda ym: (dist / "archive" / ym / "index.html").exists()  # noqa: E731
    (out / "index.html").write_text(page(f"year/{y}", f"{y} in launches", desc, body(d, have), ctx, here="stats"), encoding="utf-8")
    return [SITE + f"year/{y}/"]


def es_table(d):
    y = d["year"]
    L = flown(d)
    st = {
        f"{y} in launches": f"{y} en lanzamientos",
        f"Every rocket launch of {y} that Launch Library 2 lists as flown, month by month, with the busiest providers, rockets and pads.":
            f"Cada lanzamiento de {y} que Launch Library 2 registra como realizado, mes por mes, con los proveedores, cohetes y plataformas más activos.",
        f"Every launch of {y} that Launch Library 2 lists as flown, month by month.": f"Cada lanzamiento de {y} que Launch Library 2 registra como realizado, mes por mes.",
        "Month by month": "Mes por mes", "By provider": "Por proveedor", "By rocket": "Por cohete", "By pad": "Por plataforma",
        f"Launches each month of {y}": f"Lanzamientos de cada mes de {y}",
        "Success": "Éxito", "Failure": "Falla", "Partial failure": "Falla parcial",
        "Success rates, the states and how often countdowns were scrubbed are on ": "Las tasas de éxito, los estados y la frecuencia de las suspensiones están en ",
        "Launch statistics": "Estadísticas de lanzamientos",
        f"From Launch Library 2's own record (The Space Devs), fetched {S.day(d['fetched'])}. Counted: launches with a result of success, failure or partial failure.":
            f"Del propio registro de Launch Library 2 (The Space Devs), consultado el {S.day(d['fetched']).replace(' ', ' de ', 1)}. Se cuentan los lanzamientos con resultado de éxito, falla o falla parcial.",
        f"{len(L):,} launches": f"{len(L):,} lanzamientos",
    }
    for i, m in enumerate(S.MONTHS):
        st.setdefault(m, MONTHS_ES[i].capitalize())
        st.setdefault(m[:3], MONTHS_ES[i][:3].capitalize())
    return {"_note": "The year in launches (Phase 18 E1, year_page.py --es makes this file). Static only: the page has no script.",
            "static": st, "exact": {},
            "patterns": [["(?P<a>[\\d,]+) successful, (?P<b>[\\d,]+) failed and (?P<c>[\\d,]+) partly failed\\.", "{a} exitosos, {b} fallidos y {c} con falla parcial."],
                         ["(?P<n>[\\d,]+) launches", "{n} lanzamientos"]]}


if __name__ == "__main__":
    import sys
    if "--es" in sys.argv:
        (ROOT / "data/es/86-year.json").write_text(json.dumps(es_table(S.load()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
