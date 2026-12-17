"""Embeddable countdown (Phase 17 D1, /embed/ and /embed/help/, src/embed.js, src/embed_help.js, tests/embed.cjs, tests/test_embed.py): a small framed page with the next
launch's countdown, its name, rocket and pad, the liftoff time in the viewer's own zone, a link to the launch page (where Look Up lives) and a credit link back. Choose
a launch (?launch=<id>), a provider (?provider=<key>), a pad (?pad=<slug>, the slug of its /pad/<slug>/ page), a ticker of the next three launches (?view=ticker),
a language (?lang=es), a look (?theme=light) and a size (?size=s|m|l: the type size; /embed/help/ writes the matching width and height, SIZES in embed_help.js). The page carries no cookie, writes nothing to storage, loads
nothing from another site and its policy allows only this site's own script and style, no connection and no form. The launch list it picks from is written into
the page at build time (the next 40 launches), so it works with nothing else to fetch; a page left open keeps counting from the clock and says Launched when the time
comes. Honest limit: GitHub Pages cannot send the headers that say which pages may be framed, so this path is framable because nothing is blocking it, and the other
pages are not protected from framing by anything but their having nothing to click that harms (docs/SECURITY_REVIEW.md)."""
import html
import json
from pathlib import Path

SITE = "https://astroradar.io/"
HERE = Path(__file__).resolve().parent
e = html.escape
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; base-uri 'none'; form-action 'none'; "
       "connect-src 'none'; object-src 'none'")


def pad_key(pad):
    """the pad's slug, the same as its /pad/<slug>/ page (calendar_feeds.pad_slug), or empty when the feed names no pad"""
    import calendar_feeds
    return calendar_feeds.pad_slug(pad) if (pad or {}).get("n") else ""


def pad_label(pad):
    """the pad's name and the first part of its place (Space Launch Complex 40, Cape Canaveral SFS): names only, as the feed writes them"""
    n, full = (pad or {}).get("n") or "", (pad or {}).get("full") or ""
    rest = full[len(n):].lstrip(", ") if n and full.startswith(n) else ""
    first = rest.split(",")[0].strip()
    return n + (", " + first if first else "")


def _ok(f):
    return isinstance(f, dict) and f.get("id") and f.get("utc")


def data(feed, now, ctx):
    """the next 40 launches, plus the next launch of every provider and pad past them, so ?provider= and ?pad= always find theirs"""
    import launch_pages as lp
    fs = [f for f in (feed or {}).get("launches") or [] if _ok(f)]
    keep = set(range(min(40, len(fs))))
    seen_p = {fs[i].get("prov") for i in keep}
    seen_d = {pad_key(fs[i].get("pad")) for i in keep}
    for i, f in enumerate(fs[40:], 40):
        p, d = f.get("prov"), pad_key(f.get("pad"))
        if (p and p not in seen_p) or (d and d not in seen_d):
            keep.add(i)
            seen_p.add(p)
            seen_d.add(d)
    out = []
    for i in sorted(keep):
        f = fs[i]
        out.append({"id": f["id"], "n": lp.short_name(f.get("mis"), f.get("veh")), "v": str(f.get("veh") or ""), "p": f.get("prov") or "", "u": f["utc"],
                    "s": f.get("st") or "", "pd": (f.get("pad") or {}).get("n") or "", "pk": pad_key(f.get("pad"))})
    return out


def widget(feed, now, ctx):
    d = json.dumps({"l": data(feed, now, ctx)}, separators=(",", ":")).replace("</", "<\\/")
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n<meta name="robots" content="noindex">\n<meta name="color-scheme" content="dark light">\n'
            '<title>Astro Radar launch countdown</title>\n<link rel="stylesheet" href="/embed.css">\n</head>\n<body>\n'
            '<main class="em" id="em" aria-live="off">\n<p class="k" id="emK">Next launch</p>\n<h1 id="emN">Loading</h1>\n<p class="s" id="emS"></p>\n'
            '<p class="c" id="emC" role="timer" aria-label="Countdown"></p>\n<p class="t" id="emT"></p>\n'
            '<p class="l"><a id="emL" href="https://astroradar.io/" target="_blank" rel="noopener">Can you see it from your ZIP?</a> '
            '<a class="cr" id="emR" href="https://astroradar.io/" target="_blank" rel="noopener">Astro Radar</a></p>\n</main>\n'
            '<nav class="tk" id="emTkW" aria-label="Next launches"><ol id="emTk"></ol>'
            '<a class="cr" id="emTkR" href="https://astroradar.io/" target="_blank" rel="noopener">Astro Radar</a></nav>\n'
            f'<script type="application/json" id="emD">{d}</script>\n<script src="/embed.js"></script>\n</body>\n</html>\n')


def help_page(ctx, page, feed, now):
    fs = [f for f in (feed or {}).get("launches") or [] if _ok(f)]
    provs = sorted({f.get("prov") for f in fs if f.get("prov") and f.get("prov") != "other"})   # "other" is not a provider anyone would choose
    names = {p: ((ctx.get("providers") or {}).get(p) or {}).get("n") or p for p in provs}
    opts = "".join(f'<option value="{e(p)}">{e(names[p])}</option>' for p in sorted(provs, key=lambda k: names[k].lower()))
    pads = {}
    for f in fs:
        k = pad_key(f.get("pad"))
        if k and k not in pads:
            pads[k] = pad_label(f.get("pad"))
    popts = "".join(f'<option value="{e(k)}">{e(pads[k])}</option>' for k in sorted(pads, key=lambda k: pads[k].lower()))
    body = (
        '<p class="sub">Put a live countdown to a launch on your own site. Free, no account, no ads, nothing tracked.</p>\n'
        '<h2>Choose</h2><div class="eh" id="ehF"><label>Which launch<select id="ehW"><option value="">The next launch</option>'
        '<option value="provider">The next launch of a provider</option><option value="pad">The next launch from a pad</option>'
        '<option value="launch">One launch</option><option value="ticker">The next three launches, in one line</option></select></label>'
        f'<label id="ehPL" hidden>Provider<select id="ehP">{opts}</select></label><label id="ehDL" hidden>Pad<select id="ehD">{popts}</select></label>'
        '<label id="ehLL" hidden>Launch<select id="ehX"></select></label>'
        '<label>Language<select id="ehG"><option value="">English</option><option value="es">Español</option></select></label>'
        '<label>Look<select id="ehT"><option value="">Dark</option><option value="light">Light</option></select></label>'
        '<label>Size<select id="ehZ"><option value="s">Small</option><option value="" selected>Medium</option><option value="l">Large</option></select></label></div>\n'
        '<h2>Preview</h2><iframe id="ehI" class="ehi" tabindex="-1" title="Preview of the countdown" src="/embed/" width="360" height="230" loading="lazy"></iframe>\n'
        '<h2>Copy this</h2><p>Paste it where the countdown should appear.</p><textarea id="ehC" class="ehc" rows="4" readonly aria-label="Embed code"></textarea>'
        '<p><button class="btn" type="button" id="ehB">Copy the code</button> <span id="ehM" role="status"></span></p>\n'
        '<h2>What it does</h2><ul><li>Shows the countdown, the launch name, the rocket and the pad, and the liftoff time in your visitor\'s own time zone.</li>'
        '<li>The ticker shows the next three launches in one line, each with its day and time in your visitor\'s own time zone, each linking to its page.</li>'
        '<li>Links to the launch\'s page on Astro Radar, where a visitor can see whether it is visible from their ZIP code, and credits Astro Radar.</li>'
        '<li>Sets no cookie, keeps nothing in the visitor\'s browser, loads nothing from any other site and sends nothing anywhere.</li>'
        '<li>Launch times come from <a href="https://thespacedevs.com/llapi" target="_blank" rel="noopener">Launch Library 2</a> and are as of the last update of this site: '
        'a launch that moves after that is not shown moved until the page is refreshed, so for a launch day, link to the launch page too.</li>'
        '<li>Size: small, medium or large sets the type size, and the code carries the width and height to match. It adjusts to what you give it, '
        'down to 280 wide for the countdown and 320 for the ticker.</li></ul>\n'
        '<p class="muted">Astro Radar is independent and not affiliated with any launch provider. Questions: <a href="/press/">Press and contact</a>.</p>\n')
    return page("embed/help", "Embed a launch countdown", "Put a live countdown to the next launch, or to one launch, provider or pad, or a ticker of the next three, on your own site: copy and paste, free, no tracking, in English and Spanish.",
                body, ctx, script=False, head='<script src="/embed_help.js" defer></script>\n')


CSS = ".eh [hidden]{display:none}.eh{display:grid;gap:var(--s3);grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr))}.eh label{display:grid;gap:4px;color:var(--fg-2);font-size:var(--t-s)}.eh select{min-height:44px;font:inherit;color:var(--fg);background:var(--surface-2);border:0;border-radius:12px;padding:0 12px}.ehi:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.ehi{max-width:100%;border:0;border-radius:16px;background:var(--surface)}.ehc{width:100%;font:13px/1.4 ui-monospace,Consolas,monospace;color:var(--fg);background:var(--surface-2);border:0;border-radius:12px;padding:12px;box-sizing:border-box}\n"


def write_all(dist, ctx, page, feed, now):
    (dist / "embed").mkdir(parents=True, exist_ok=True)
    (dist / "embed" / "index.html").write_text(widget(feed, now, ctx), encoding="utf-8")
    (dist / "embed" / "help").mkdir(parents=True, exist_ok=True)
    (dist / "embed" / "help" / "index.html").write_text(help_page(ctx, page, feed, now), encoding="utf-8")
    for n in ("embed.css", "embed.js", "embed_help.js"):
        src = HERE / "src" / n
        (dist / n).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    return [SITE + "embed/help/"]
