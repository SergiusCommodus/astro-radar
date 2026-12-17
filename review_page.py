"""George's review (Phase 19 A1, A2): every page and feature added in Phases 12 to 18, from data/review.json.

/review/ is a private page for George to walk on his phone: noindex, not in the sitemap, linked from no page, no Spanish twin (es_site.pages_of
leaves it out), no script, nothing stored. docs/REVIEW.md is the same list with a keep, change or redo slot per item:
python review_page.py --md writes it (run it after editing data/review.json; tests/test_review_page.py checks the two agree)."""
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape


def data():
    return json.loads((HERE / "data/review.json").read_text(encoding="utf-8"))


def items():
    """(group, item) for every item, in order"""
    return [(g["name"], it) for g in data()["groups"] for it in g["items"]]


def resolve(dist):
    """@launch: the soonest upcoming launch with a page in this build (its Get alerts bell and Talk about it on Astro), from the feed the build
    inlined, so a flown launch's page is never picked; @brief: the soonest one that shows a mission brief, else @launch; the Launches list when
    the build has none. @year: the newest year page the build wrote (it writes only the stats record's year), else the stats page."""
    import json
    up, brief = None, None
    try:
        feed = json.loads((dist / "launches.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        feed = {}
    for L in sorted((x for x in feed.get("launches") or [] if isinstance(x, dict) and x.get("id") and x.get("utc")), key=lambda x: str(x["utc"])):
        f = dist / "launch" / str(L["id"]) / "index.html"
        if not f.exists():
            continue
        href = "/launch/" + str(L["id"]) + "/"
        up = up or href
        if brief is None and '<section class="flag">' in f.read_text(encoding="utf-8"):
            brief = href
        if up and brief:
            break
    up = up or "/#launches"
    years = sorted(d.name for d in (dist / "year").glob("[0-9][0-9][0-9][0-9]") if (d / "index.html").exists()) if (dist / "year").exists() else []
    return {"@launch": up, "@brief": brief or up, "@year": f"/year/{years[-1]}/" if years else "/stats/"}


MD_LINK = {"@year": "this year's page (from Launch statistics)", "@launch": "any upcoming launch page (from the Launches list)", "@brief": "a big mission's launch page (Starliner, Artemis, Europa and the like)"}


def body(links=None):
    links = links or {}
    out = ('<p class="sub">Everything added in Phases 12 to 18, newest first in each group. Open each one on your phone and say keep, change or redo '
           'for it in docs/REVIEW.md or to the planner. This page is private: no search engine lists it and no page links to it.</p>\n')
    for g in data()["groups"]:
        lis = []
        for it in g["items"]:
            more = f' · <a href="{e(it["u2"])}">{e(it["u2"])}</a>' if it.get("u2") else ""
            u = links.get(it["u"], it["u"])
            lis.append(f'<li><a href="{e(u)}">{e(it["t"])}</a><span>{e(it["w"])}</span>'
                       f'<span class="muted">Phase {e(it["p"])}{more}</span></li>')
        out += f'<h2>{e(g["name"])}</h2>\n<ul class="fl">' + "".join(lis) + "</ul>\n"
    return out


def write(dist, ctx, page):
    """the page; returns no address, so the sitemap never lists it"""
    out = dist / "review"
    out.mkdir(parents=True, exist_ok=True)
    head = '<meta name="robots" content="noindex,nofollow">\n'
    desc = "A private list of what was added to Astro Radar in Phases 12 to 18, for review."
    (out / "index.html").write_text(page("review", "Review", desc, body(resolve(dist)), ctx, head=head), encoding="utf-8")
    return []


def md():
    lines = ["# Review: Phases 12 to 18", "",
             "For George. Every page and feature added in Phases 12 to 18, newest and most visible first in each group. Open the link (or walk",
             "https://astroradar.io/review/ on your phone, the same list), then write keep, change or redo after the colon, with a few words for change or redo.",
             f"Made from `data/review.json` by `python review_page.py --md`; {len(items())} items.", ""]
    for g in data()["groups"]:
        lines += [f"## {g['name']}", ""]
        for it in g["items"]:
            link = (MD_LINK[it["u"]] if it["u"] in MD_LINK else SITE.rstrip("/") + it["u"]) + (" and " + SITE.rstrip("/") + it["u2"] if it.get("u2") else "")
            lines.append(f"- **{it['t']}** (Phase {it['p']}): {it['w']} {link}")
            lines.append("  keep / change / redo:")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    if "--md" in sys.argv:
        (HERE / "docs/REVIEW.md").write_text(md(), encoding="utf-8")
        print(f"docs/REVIEW.md: {len(items())} items")
