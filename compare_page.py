"""Compare rockets (Phase 15 M5, /compare/, src/compare.js, tests/compare.cjs, tests/test_compare_page.py): two or three rockets side by side, one plain row per
fact. Every value is Launch Library 2's own record (data/rockets.json, made by scripts/fetch_rockets.py; shown credited with its fetch date, as on the rocket
pages) or a count from the launch feed; a value the record does not hold shows "Not listed", never a guess. The page works without a script (it writes
three rockets into the table); compare.js adds three keyboard friendly selects (native selects) and keeps the choice in the address (?r=falcon-9,electron).
The cells are formatted here, once, and handed to the script as data, so the script and the build can never disagree. No hyphens in copy."""
import html
import json

import rocket_pages as rp

MISSING = "Not listed"
ROWS = ("Maker", "First flight", "Height", "Diameter", "Stages", "Liftoff mass", "Liftoff thrust", "To low Earth orbit", "To geostationary transfer", "Reusable",
        "Launches", "Successful", "Failed", "Booster landings", "Launches in the next 30 days")
DEFAULT = 3


def cells(r, soon):
    """the display text of every row for one rocket, in ROWS order"""
    def n(k):
        return r.get(k) if isinstance(r.get(k), (int, float)) else None
    out = [r.get("mf") or MISSING,
           (r.get("maiden") or "")[:4] or MISSING,
           rp._ft(n("length")) if n("length") else MISSING,
           rp._ft(n("diameter")) if n("diameter") else MISSING,
           str(int(n("stages"))) if n("stages") else MISSING,
           f"{n('mass'):,.0f} t" if n("mass") else MISSING,
           f"{n('thrust'):,.0f} kN" if n("thrust") else MISSING,
           rp._lb(n("leo")) if n("leo") else MISSING,
           rp._lb(n("gto")) if n("gto") else MISSING,
           ("Yes" if r["reusable"] else "No") if r.get("reusable") is not None else MISSING,
           f"{int(n('total')):,}" if n("total") is not None else MISSING,
           f"{int(n('ok')):,}" if n("ok") is not None else MISSING,
           f"{int(n('fail')):,}" if n("fail") is not None else MISSING,
           f"{int(n('land_ok') or 0):,} of {int(n('land_try')):,}" if n("land_try") else MISSING,
           f"{soon:,}"]
    return out


def pool(feed, now):
    """the rockets that have specs (Launch Library's record), each with its cells; the feed's launches in the next 30 days count as the last row"""
    out = []
    for r in rp.data()["rockets"]:
        if r.get("feed_only") or not (r.get("length") or r.get("mass") or r.get("leo") or r.get("total")):
            continue
        up, _ = rp._flights(feed, r)
        soon = len([1 for f, w in up if f.get("st") != "flight" and w > now])
        out.append({"s": r["slug"], "n": r["name"], "c": cells(r, soon)})
    return out


def table(sel):
    e = html.escape
    head = "".join(f'<th scope="col"><a href="/rocket/{e(r["s"])}/">{e(r["n"])}</a></th>' for r in sel)
    body = "".join(f'<tr><th scope="row">{e(row)}</th>' + "".join(f'<td>{e(r["c"][i])}</td>' for r in sel) + "</tr>" for i, row in enumerate(ROWS))
    return (f'<table class="cmp-t" id="cmpT"><caption class="sr">Specifications side by side</caption><thead><tr><th scope="col"><span class="sr">Fact</span></th>{head}</tr></thead><tbody>{body}</tbody></table>')


def page(feed, ctx, info_page, now):
    e = html.escape
    P = pool(feed, now)
    if len(P) < 2:
        return info_page("compare", "Compare rockets", "Put two or three rockets side by side: height, payload, thrust, flight record and landings.",
                         '<p class="sub">The rocket record is not in this build yet, so there is nothing to compare.</p>', ctx, here="compare")
    sel = [r for r in P if r["c"][2] != MISSING and r["c"][5] != MISSING][:DEFAULT] or P[:DEFAULT]
    fetched = (rp.data()["fetched"] or "")[:10]
    data = json.dumps({"rows": list(ROWS), "missing": MISSING, "default": [r["s"] for r in sel], "rockets": P}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    opts = lambda cur, none: ("<option value=\"\">None</option>" if none else "") + "".join(f'<option value="{e(r["s"])}"{" selected" if r["s"] == cur else ""}>{e(r["n"])}</option>' for r in P)
    picks = "".join(f'<label class="cmp-l" for="cmpS{i}"><span>Rocket {i + 1}</span><select id="cmpS{i}" class="cmp-s" data-i="{i}">'
                    + opts(sel[i]["s"] if i < len(sel) else "", i >= 2) + "</select></label>" for i in range(DEFAULT))
    body = ('<p class="sub">Two or three rockets, one row per fact. A fact Launch Library does not hold shows Not listed.</p>\n'
            f'<form class="cmp-p" id="cmpP">{picks}</form>\n'
            f'<div class="cmp-w" role="region" aria-label="Rocket comparison" tabindex="0">{table(sel)}</div>\n'
            '<p class="cmp-a"><button type="button" class="btn" id="cmpCopy" hidden>Copy link to this comparison</button><span id="cmpMsg" role="status"></span></p>\n'
            f'<script type="application/json" id="cmpData">{data}</script>\n'
            f'<p class="muted">Specs and flight counts are from Launch Library 2 (The Space Devs), fetched {e(fetched)}; counts change after every launch. '
            'Launches in the next 30 days are counted from the launch feed. Astro Radar is independent and is not affiliated with any rocket maker or launch provider. '
            '<a href="/rocket/">Every rocket</a>.</p>')
    head = '<script src="/compare.js" defer></script>\n'
    return info_page("compare", "Compare rockets", "Put two or three rockets side by side: height, payload, thrust, flight record and landings, from Launch Library 2.",
                     body, ctx, head=head, here="compare")


CSS = """
.cmp-p{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));margin:16px 0}@media(max-width:600px){.cmp-p{gap:8px}.cmp-l span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
.cmp-l{display:grid;gap:4px;font-size:var(--t-s,16px);color:var(--fg-2)}
.cmp-s{min-height:44px;padding:0 12px;border-radius:12px;border:0;background:var(--surface-2);color:var(--fg);font:inherit;font-size:16px}
.cmp-w{overflow-x:auto;border-radius:16px;background:var(--surface);padding:4px 12px;margin:0 0 12px}
.cmp-t{width:100%;border-collapse:collapse;table-layout:fixed;font-size:14px}
.cmp-t th,.cmp-t td{text-align:left;vertical-align:top;padding:10px 4px;border-top:1px solid var(--line);overflow-wrap:break-word;hyphens:none;font-weight:400}
.cmp-t thead th,.cmp-t thead td{border-top:0;font-weight:600}
.cmp-t tbody th{color:var(--fg-2);width:26%}
.cmp-t thead a{display:inline-flex;align-items:center;min-height:44px;color:var(--fg)}
.cmp-a{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:0 0 16px;min-height:44px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
"""
