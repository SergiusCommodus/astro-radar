"""George's review (Phase 19 A1, A2; tap to review, Phase 21 R2): every page and feature added in Phases 12 to 18 and the effects that stay
behind ?fx=1 (Phase 20), from data/review.json.

/review/ is a private page for George to walk on his phone: noindex, not in the sitemap, linked from no page, no Spanish twin (es_site.pages_of
leaves it out). Each item has Keep, Change and Redo buttons and an optional note, and Copy my answers makes one short text block to paste into
the planner chat (src/review.js, loaded from the head; nothing is stored or sent, so a reload starts over). docs/REVIEW.md is the same list with a
keep, change or redo slot per item: python review_page.py --md writes it (run it after editing data/review.json; tests/test_review_page.py checks
the two agree, tests/review.cjs taps every button)."""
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
    out = ('<p class="sub">Everything added in Phases 12 to 18, and the effects that stay behind the preview switch. Open each one, then tap '
           'Keep, Change or Redo and add a note if you like. When you are done, press Copy my answers and paste the text into the planner chat. '
           'Nothing is saved or sent, so a reload starts over. This page is private: no search engine lists it and no page links to it. '
           'A link with ?fx=1 turns the effects on in this browser; <a href="/?fx=0">?fx=0</a> turns them off.</p>\n')
    n = 0
    for g in data()["groups"]:
        lis = []
        for it in g["items"]:
            n += 1
            more = f' · <a href="{e(it["u2"])}">{e(it["u2"])}</a>' if it.get("u2") else ""
            u = links.get(it["u"], it["u"])
            pick = "".join(f'<button type="button" class="rv-b" data-a="{a.lower()}" aria-pressed="false">{a}</button>' for a in ("Keep", "Change", "Redo"))
            lis.append(f'<li class="rv-i" data-n="{n}" data-t="{e(it["t"])}"><a href="{e(u)}">{e(it["t"])}</a><span>{e(it["w"])}</span>'
                       f'<span class="muted">Phase {e(it["p"])}{more}</span>'
                       f'<span class="rv-p" role="group" aria-label="{e(it["t"])}">{pick}</span>'
                       f'<label class="rv-n">Note (optional)<input type="text" maxlength="200" autocomplete="off" aria-label="Note on {e(it["t"])} (optional)"></label></li>')
        out += f'<h2>{e(g["name"])}</h2>\n<ul class="fl rv">' + "".join(lis) + "</ul>\n"
    out += ('<p class="rv-a"><button type="button" class="btn pri" id="rvCopy">Copy my answers</button> <span id="rvMsg" role="status"></span></p>\n'
            '<label class="rv-o" for="rvOut" hidden>Your answers</label><textarea id="rvOut" class="rv-o" rows="8" readonly hidden></textarea>\n')
    return out


def write(dist, ctx, page):
    """the page; returns no address, so the sitemap never lists it"""
    out = dist / "review"
    out.mkdir(parents=True, exist_ok=True)
    head = ('<meta name="robots" content="noindex,nofollow">\n<link rel="stylesheet" href="/review.css">\n'
            '<script src="/review.js" defer></script>\n')
    desc = "A private list of what was added to Astro Radar in Phases 12 to 18, and the effects behind the preview switch, for review."
    for f in ("review.js", "review.css"):
        (dist / f).write_bytes((HERE / "src" / f).read_bytes())
    (out / "index.html").write_text(page("review", "Review", desc, body(resolve(dist)), ctx, head=head), encoding="utf-8")
    return []


def md():
    lines = ["# Review: Phases 12 to 18 and the preview effects", "",
             "For George. Every page and feature added in Phases 12 to 18 and the effects that stay behind ?fx=1, newest and most visible first in each group. Open the link (or walk",
             "https://astroradar.io/review/ on your phone, the same list, and tap Keep, Change or Redo there), then write keep, change or redo after the colon, with a few words for change or redo.",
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
