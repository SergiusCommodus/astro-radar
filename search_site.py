"""Site search (Phase 13 M1, src/search.js, src/search.css, tests/test_search.py): a search box on every page, one small index file read only when it opens.

The index is made from the built pages themselves (title and path of every page that is not noindex), after the Spanish twin is written, so it
holds exactly what the site has and the Spanish pages search their own Spanish titles: dist/search.json and dist/es/search.json,
{"g": [group names], "e": [[title, path, group, kind], ...]}. Nothing is sent anywhere; the box filters the list in the browser.
Groups: Launches, Places, Providers, Learn, Pages. Per launch pages of the archive are left out (hundreds, little use); the archive's own index is in.
Change `KINDS` and `GROUPS` together with data/es/67-search.json."""
import html
import json
import re
from pathlib import Path

GROUPS = ("Launches", "Places", "Providers", "Learn", "Pages")
GROUPS_ES = ("Lanzamientos", "Lugares", "Proveedores", "Aprender", "Páginas")
# path prefix -> (group index, kind): first match wins
KINDS = (
    ("launch/", 0, "Launch"), ("sky/", 0, "Sky"), ("week/", 0, "Week"), ("archive/", 0, "Archive"), ("calendar/", 0, "Calendar"),
    ("pad/", 1, "Pad"), ("guide/", 1, "Guide"), ("going/", 1, "Guide"), ("spacecoast/", 1, "Guide"), ("vandenberg/", 1, "Guide"), ("starbase/", 1, "Guide"), ("see/", 1, "Where to see"),
    ("map/", 1, "Map"), ("embed/help/", 3, "Tool"), ("wall/", 3, "Tool"), ("compare/", 3, "Tool"), ("satellites/", 3, "Tool"),
    ("provider/", 2, "Provider"),
    ("teachers/", 3, "Teachers"), ("academy/glossary/", 3, "Glossary"), ("academy/flashcards/", 3, "Flashcards"), ("academy/course/", 3, "Course"), ("academy/", 3, "Lesson"), ("rocket/", 3, "Rocket"), ("stats/", 3, "Statistics"),
)
KIND_ES = {"Launch": "Lanzamiento", "Sky": "Cielo", "Week": "Semana", "Archive": "Archivo", "Calendar": "Calendario", "Pad": "Plataforma", "Guide": "Guía",
           "Where to see": "Dónde verlo", "Map": "Mapa", "Tool": "Herramienta", "Provider": "Proveedor", "Glossary": "Glosario", "Teachers": "Docentes", "Flashcards": "Tarjetas", "Course": "Curso", "Lesson": "Lección", "Rocket": "Cohete",
           "Statistics": "Estadísticas", "Page": "Página"}
SKIP = ("artifact.html", "404.html", "offline.html")


def _rel(p, dist):
    r = p.relative_to(dist).as_posix()
    return r[:-len("index.html")] if r.endswith("index.html") else r


def entries(dist, es=False):
    dist = Path(dist)
    out = []
    root = dist / "es" if es else dist
    for p in sorted(root.rglob("index.html")):
        rel = _rel(p, dist)
        sub = rel[3:] if es else rel
        if not es and rel.startswith("es/"):
            continue
        if sub.startswith(("search/", "signin/", "offline", "history/")):
            continue
        if re.match(r"archive/[^/]+/$", sub) and not re.match(r"archive/\d{4}-\d{2}/$", sub):
            continue  # one page per flown launch: left out
        if re.match(r"archive/\d{4}-\d{2}/$", sub):
            continue
        t = p.read_text(encoding="utf-8")
        if re.search(r'<meta name="robots" content="[^"]*noindex(?![^>]*data-thin)', t) or "http-equiv=\"refresh\"" in t:
            continue
        m = re.search(r"<title>(.*?)</title>", t, re.S)
        if not m:
            continue
        title = html.unescape(m.group(1))
        title = re.sub(r"\s*[·|]\s*Astro Radar\s*$", "", title).strip() or "Astro Radar"
        if sub == "":
            title = "Astro Radar" if not es else "Astro Radar"
        g, k = 4, "Page"
        for pre, gi, kind in KINDS:
            if sub.startswith(pre):
                g, k = gi, kind
                break
        if sub == "academy/":
            k = "Course"
        out.append([title, "/" + rel, g, KIND_ES[k] if es else k])
        if sub == "academy/glossary/":  # every glossary word is searchable and lands on its line
            for tid, name in re.findall(r'<dt id="([^"]+)">(.*?)</dt>', t):
                out.append([html.unescape(name), "/" + rel + "#" + tid, 3, KIND_ES["Glossary"] if es else "Glossary"])
    return out


def write_index(dist):
    """both indexes; returns (english count, spanish count)"""
    dist = Path(dist)
    n = []
    for es in (False, True):
        e = entries(dist, es)
        if es and not e:
            n.append(0)
            continue
        d = {"g": list(GROUPS_ES if es else GROUPS), "e": e}
        path = dist / ("es/search.json" if es else "search.json")
        path.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        n.append(len(e))
    return tuple(n)


def page(ctx, info_page):
    """/search/: the same box inline (for a phone's More item without the script, a link someone shares, and keyboards); not in the sitemap (noindex)"""
    body = ('<p class="sub">Launches, places, providers and courses on this site.</p>\n<div id="srchPage"></div>\n'
            '<noscript><p>Search needs JavaScript. Browse instead: <a href="/#launches">Launches</a>, <a href="/guide/">Go watch</a>, '
            '<a href="/provider/">Providers</a>, <a href="/academy/">Academy</a>.</p></noscript>\n')
    head = '<meta name="robots" content="noindex">\n<link rel="stylesheet" href="/search.css">\n'
    return info_page("search", "Search", "Search Astro Radar: launches, places, providers and Academy courses.", body, ctx, head=head, here="search")
