"""Mission briefs on flagship launch pages (Phase 18 E2): what the mission is, where it goes and its key dates, only from the mission's
own official pages, read by a research agent and kept in data/missions_flagship.json with the day read (docs/research_missions18.json).
A launch gets a brief when its feed id is in the file, or its mission name matches the entry's `match` (hyphens and case aside).
Spanish: python flagship.py --es writes data/es/88-flagship.json."""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
e = html.escape
MONTHS = "January February March April May June July August September October November December".split()
MONTHS_ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def load():
    p = ROOT / "data/missions_flagship.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"missions": {}}


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", str(t or "").lower()).strip()


def find(f, d=None):
    d = d or load()
    ms = d.get("missions", {})
    if f.get("id") in ms:
        return ms[f["id"]]
    n = _norm(f.get("mis"))
    return next((m for m in ms.values() if m.get("match") and _norm(m["match"]) == n), None)


def _date(t):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
        y, mo, dd = t.split("-")
        return f'<time datetime="{t}">{MONTHS[int(mo) - 1]} {int(dd)}, {y}</time>'
    return e(t)


def section(f, d=None):
    d = d or load()
    m = find(f, d)
    if not m:
        return ""
    dates = "".join(f"<li><b>{e(x['label'])}</b>: {_date(x['date'])}</li>" for x in m.get("dates", []))
    links = " · ".join(f'<a href="{e(x["url"], quote=True)}" rel="noopener" lang="en">{e(x["title"])}</a>' for x in m.get("links", []) if x["url"].startswith("https://"))
    return (f'<section class="flag"><h3>Mission brief</h3><p>{e(m["what"])}</p><p>{e(m["where"])}</p>'
            + (f'<ul class="guide">{dates}</ul>' if dates else "")
            + f'<p class="muted">From the mission\'s own pages, read {e(d.get("read", ""))}: {links}</p></section>')


def es_table(d=None):
    d = d or load()
    st = {"Mission brief": "Resumen de la misión"}
    st[f"From the mission's own pages, read {d.get('read', '')}: "] = f"De las páginas de la propia misión, leídas el {d.get('read', '')}: "
    st[f"From the mission's own pages, read {d.get('read', '')}:"] = f"De las páginas de la propia misión, leídas el {d.get('read', '')}:"
    for m in d.get("missions", {}).values():
        es = m.get("es", {})
        st[m["what"]] = es.get("what", m["what"])
        st[m["where"]] = es.get("where", m["where"])
        for x in m.get("dates", []):
            st[x["label"]] = es.get("labels", {}).get(x["label"], x["label"])
            t = x["date"]
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
                y, mo, dd = t.split("-")
                st[f"{MONTHS[int(mo) - 1]} {int(dd)}, {y}"] = f"{int(dd)} de {MONTHS_ES[int(mo) - 1]} de {y}"
            else:
                s = t.replace("as early as ", "a partir de ")
                for i, mn in enumerate(MONTHS):
                    s = s.replace(mn, MONTHS_ES[i])
                st[t] = s
    return {"_note": "Mission briefs (Phase 18 E2, flagship.py --es makes this file). Static only.", "static": st, "exact": {}, "patterns": []}


CSS = ".flag{margin:0 0 18px}.flag h3{margin:0 0 6px}"

if __name__ == "__main__":
    import sys
    if "--es" in sys.argv:
        (ROOT / "data/es/88-flagship.json").write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
