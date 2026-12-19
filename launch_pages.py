"""A static page for every launch in the inlined feed (dist/launch/<id>/index.html), with the sitemap, robots.txt and the 404 page.

build.py calls build_pages() after it writes dist/index.html. Everything on a page comes from the feed and data/providers.json; the
visibility note is worked out from the pad, the launch time and the ranges in src/model.js (RANGE), and says it is an estimate. Each page
is small (under 20 KB): the shared files (launch.css, launch.js, mark.svg, the fonts and the share image) sit next to the main page.
"""
import html, json, math, os, pathlib, re, sys, urllib.parse, zlib
from datetime import datetime, timedelta, timezone

SITE = "https://astroradar.io/"
ID_OK = re.compile(r"[A-Za-z0-9_-]{1,80}")


def has_page(f):
    """True when the build writes /launch/<id>/ for this feed entry: a safe id, a liftoff time and a rocket (an empty mission is fine: the
    page then names it "<rocket> Launch", as for a payload not disclosed). build.py drops every other entry from the feed before any page is
    written (Phase 18 A4: an entry with no names got no page while the feeds and the wall linked it, and one with no rocket stopped the build)."""
    if not isinstance(f, dict) or not ID_OK.fullmatch(str(f.get("id") or "")) or not f.get("veh"):
        return False
    try:
        datetime.fromisoformat(str(f.get("utc")).replace("Z", "+00:00"))
    except ValueError:
        return False
    return True
STATUS = {"go": "Go for launch", "tbd": "Time to be confirmed", "hold": "On hold", "flight": "Launched"}
RESULT = {"success": "Success", "partial": "Partial failure", "failure": "Failure"}
DIRS = ["north", "north northeast", "northeast", "east northeast", "east", "east southeast", "southeast", "south southeast",
        "south", "south southwest", "southwest", "west southwest", "west", "west northwest", "northwest", "north northwest"]
R_EARTH = 6371.0
D = math.pi / 180
e = lambda s: html.escape(str(s), quote=True)


# ---------------------------------------------------------------- the sun, ported from src/model.js (sunPos, elOf, shadowFromEl, dest)
# a payload the feed does not name (ports of payloadOf, undisclosed, rocketOf, title and fullName in src/model.js: change them together;
# tests/test_seo.py checks they agree): empty, or the whole name is Unknown, TBD, TBA, TBC, N/A, None, Undisclosed or Classified, with
# Payload(s) or Satellite(s) after it and a question mark allowed. A real name only partly unknown (SatNet LEO Group TBD?) is kept
UNK = re.compile(r"^(unknown|tb[dac]|n/a|none|undisclosed|classified)( (payloads?|satellites?))?\??$", re.I)


def payload_of(name):
    s = re.sub(r"\s+", " ", str(name or "")).strip()
    return s[s.index(" | ") + 3:].strip() if " | " in s else s


GOVT_NAME = re.compile(r"^(NROL|USSF|SDA|NRO)\b", re.I)


def govt(mt, name):
    """A government or national security launch, from the feed's own words only: Launch Library's mission type is Government/Top Secret,
    or its name starts with NROL, USSF, SDA or NRO. Port of ORB.govt in src/model.js: change the two together."""
    return bool(re.match(r"government\b", str(mt or "").strip(), re.I)) or bool(GOVT_NAME.match(payload_of(name)))


def gov_badge(f):
    return '<span class="gov" title="Launch Library lists this as a government or national security launch">Government</span>' if govt(f.get("mt"), f.get("mis")) else ""


def undisclosed(name):
    s = payload_of(name)
    return not s or bool(UNK.match(s))


def rocket_of(name, vehicle=""):
    v, s = str(vehicle or "").strip(), str(name or "")
    if not v and " | " in s:
        v = s[:s.index(" | ")].strip()
    return re.sub(r"\s+Block\s+\d+.*$", "", v, flags=re.I)


def title_of(name, vehicle=""):
    """The headline: the launch's own name, or for a payload not disclosed the rocket and the word Launch (Long March 2D Launch)."""
    if not undisclosed(name):
        return re.sub(r"\s+", " ", str(name)).strip()
    v = rocket_of(name, vehicle)
    return v + " Launch" if v else "Launch"


def full_name(name, vehicle=""):
    """The rocket and the payload in one line, the rocket only once."""
    return title_of(name, vehicle) if undisclosed(name) else (str(vehicle or "").strip() + " " + title_of(name, vehicle)).strip()


def page_title(f):
    """The name · rocket title of a launch page, the calendar and Share to Astro: the headline alone for a payload not disclosed."""
    return title_of(f.get("mis"), f.get("veh")) if undisclosed(f.get("mis")) else f"{title_of(f.get('mis'))} · {f.get('veh')}"


def short_name(name, vehicle=""):
    """A port of ORB.shortName in src/model.js (change the two together; tests/test_seo.py checks they agree on every fixture name):
    the part after the vehicle and pipe, Group and Launch words dropped, parentheses dropped or folded in, the rocket for an unknown
    payload, at most 24 characters cut at a word."""
    s, v = str(name or "").strip(), str(vehicle or "").strip()
    if " | " in s:
        i = s.index(" | ")
        if not v:
            v = s[:i].strip()
        s = s[i + 3:].strip()
    s = re.sub(r"\s*\b(TB[DAC])\??\s*$", "", re.sub(r"\s+", " ", s), flags=re.I).strip()
    m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*$", s)
    if m:
        head, inner = m.group(1).strip(), m.group(2).strip()
        words = re.split(r"[\s-]+", head.lower())
        rep = any(w in words for w in re.split(r"[\s-]+", inner.lower()) if len(w) > 2)
        s = inner if not head else head if (rep or len(head) >= 12 or UNK.match(inner)) else head + " " + inner
    s = re.sub(r"\b(Group|Launch|Mission|Flight No\.?)\s+(?=[#\d])", "", s, flags=re.I)
    s = re.sub(r"\s+(Group|Launch|Mission)$", "", s, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip()
    if not s or UNK.match(s):
        s = title_of("", v)
    if len(s) > 24:
        cut = s[:25]
        sp = cut.rfind(" ")
        s = re.sub(r"[\s,;:.]+$", "", cut[:sp] if sp > 10 else s[:23]) + "…"
    return s


HERE = pathlib.Path(__file__).resolve().parent


PRINT_CSS = """
@media print{
@page{margin:16mm}
.chk li::before{box-shadow:inset 0 0 0 1.5pt #000!important}
html,body{background:#fff!important;color:#000!important}
body{font-size:12pt;line-height:1.45}
html body main.info *,html body main.info.gw *{color:#000!important;background:none!important;background-color:transparent!important;box-shadow:none!important;text-shadow:none!important}
body *{color:#000!important;background:none!important;background-color:transparent!important;box-shadow:none!important;text-shadow:none!important}
header.top,.tabbar,footer,.srch,.srch-m,.crumb,.ls-bar,.ls-dots,.ls-out,.ac-quiz,.ac-done,#acListen,[data-sharebtn],.acts,.al-bell,#copyLink,.q,.alt,details.tmore,form,button,.btn,canvas,video,iframe,.map-art,.cp-art,#stars,.vfig,.vmap,.mp-wrap,.fm,.lvg4,.nl .more{display:none!important}
main,main.info{max-width:none!important;margin:0!important;padding:0!important;width:auto!important}
h1{font-size:24pt;margin:0 0 6pt}h2{font-size:15pt;margin:14pt 0 4pt;break-after:avoid}h3{font-size:12.5pt;break-after:avoid}
.fold>*,details>*{display:block!important}details>summary{list-style:none}details>summary::-webkit-details-marker{display:none}
.ac-step,.ac-steps,.ac-lesson,figure{min-height:0!important;height:auto!important}
li,dt,dd,.ac-step,.gl-t,figure,.lp-meta>*{break-inside:avoid}
img,svg{max-width:100%!important;filter:none!important}
a{text-decoration:underline}
main a[href^="http"]::after{content:" (" attr(href) ")";font-size:9pt;word-break:break-all}
main a[href^="/"]::after{content:none}
.ul li,.vlist>*,.card,.lp-card{border:.5pt solid #999!important;border-radius:0!important}
.ul,.ul li,.facts>div,.gl-t,.ac-step{border-color:#999!important}
.ul li,.gl-t{border-top:.5pt solid #999!important}
}
"""


def share_image(f, when, path, provider_name, logo, note=None, square=False):
    """The launch's share card (og:image), 1200 by 630 JPEG: deep space with a few stars and the hero's NASA night photograph along the bottom, the
    provider's logo (assets/providers/png/, made by scripts/render_logo_pngs.cjs) or its name, the short name, the day and, for a US pad, the time there with its zone (never UTC),
    the vehicle and pad, and the Astro Radar mark. `square` makes the 1080 by 1080 card for X and Instagram (share-square.jpg), the same design with the
    text lower. Needs Pillow; returns False without it (the page then keeps the site's image)."""
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
    except ImportError:
        return False
    W, H = (1080, 1080) if square else (1200, 630)
    ty = 330 if square else 150  # where the name starts

    def font(n, size):
        try:
            return ImageFont.truetype(str(HERE / "assets" / "fonts" / n), size)
        except OSError:
            return ImageFont.load_default(size)

    im = Image.new("RGB", (W, H), (3, 5, 11))
    d = ImageDraw.Draw(im)
    for y in range(H):  # the page's gradient, darkest at the top
        k = y / H
        d.line([(0, y), (W, y)], fill=(round(3 + 3 * k), round(5 + 5 * k), round(11 + 13 * k)))
    rnd = __import__("random").Random(zlib.crc32(str(f.get("id")).encode()))
    for _ in range(90):
        x, y, a = rnd.randrange(W), rnd.randrange(int(H * .62)), rnd.randrange(70, 220)
        d.point((x, y), fill=(a, a, min(255, a + 25)))
    # the planet: the site's one scene, the hero's NASA night photograph (assets/earth/hero-wide-2560, ISS030E055569), its limb low on the
    # card under the text; its top rows are already faded into the page color
    ph = HERE / "assets" / "earth" / "hero-wide-2560.webp"
    if ph.exists():
        pim = Image.open(ph).convert("RGB")
        pim = pim.resize((W, round(pim.height * W / pim.width)), Image.LANCZOS)
        top = round(H * .74 - pim.height * .3)
        mask = Image.linear_gradient("L").resize((W, pim.height)).point(lambda v: min(255, v * 4))
        im.paste(pim, (0, top), mask)
    d = ImageDraw.Draw(im)
    # the provider: its logo, else its name
    x0, y0 = 72, 64
    lp = HERE / "assets" / "providers" / "png" / (pathlib.Path(logo).stem + ".png") if logo else None
    if lp and lp.exists():
        lg = Image.open(lp).convert("RGBA")
        s = min(56 / lg.height, 360 / lg.width)
        lg = lg.resize((max(1, round(lg.width * s)), max(1, round(lg.height * s))), Image.LANCZOS)
        im.paste(lg, (x0, y0 + (56 - lg.height) // 2), lg)
    else:
        d.text((x0, y0 + 6), str(provider_name or "").upper()[:28], font=font("barlow-600.woff2", 34), fill=(238, 240, 255))
    # the Astro Radar mark, top right
    mk = HERE / "assets" / "apple-touch-icon.png"
    tf = font("barlow-condensed-600.woff2", 34)
    label = "ASTRO RADAR"
    tw = d.textlength(label, font=tf)
    if mk.exists():
        m = Image.open(mk).convert("RGB").resize((52, 52), Image.LANCZOS)
        im.paste(m, (int(W - 72 - tw - 64), y0 + 2))
    d.text((W - 72 - tw, y0 + 10), label, font=tf, fill=(238, 240, 255))
    # the short name, as large as fits
    name = short_name(f.get("mis"), f.get("veh")).upper()
    size = 132
    while size > 56 and d.textlength(name, font=font("barlow-condensed-600.woff2", size)) > W - 144:
        size -= 4
    d.text((x0, ty), name, font=font("barlow-condensed-600.woff2", size), fill=(238, 240, 255))
    y = ty + size + 14
    date = pad_when(when, f.get("tz"))
    d.text((x0, y), date.upper(), font=font("barlow-600.woff2", 36), fill=(196, 203, 227))
    pad = (f.get("pad") or {}).get("n") or ""
    d.text((x0, y + 52), " · ".join(x for x in ("Payload not disclosed" if undisclosed(f.get("mis")) else f.get("veh"), pad) if x)[:70], font=font("barlow-500.woff2", 30), fill=(167, 176, 206))
    if note:  # Part C: the result of a flown launch, or the city that may see it best (card_note)
        d.text((x0, y + 100), note[:64].upper(), font=font("barlow-600.woff2", 28), fill=(140, 200, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=80, optimize=True, progressive=True)
    return True


def card_note(f, kind, ctx):
    """one more line on a share card (Part C): a flown launch's result, or for one still to come the city of data/cities.json that may see it
    best, only a Yes or Likely from the model (a picture cannot carry the caveat, so a Maybe is left out); none otherwise"""
    try:
        gone = datetime.fromisoformat(str(f.get("utc")).replace("Z", "+00:00")) <= ctx["now"]
    except (KeyError, TypeError, ValueError):
        gone = False
    if kind != "up" or f.get("st") == "flight" or gone:  # a launch that has left the pad is never "may be seen", whatever list it is in
        r = RESULT.get(f.get("res") or "")
        return f"Launched · {r}" if r else None
    v = (ctx.get("city_views") or {}).get(f.get("id")) or {}
    rank = {"Yes": 0, "Likely": 1}
    best = sorted((c for c in ctx.get("city_list") or [] if (v.get(c["key"]) or {}).get("level") in rank),
                  key=lambda c: (rank[v[c["key"]]["level"]], v[c["key"]].get("padKm") or 0))
    if not best:
        return None
    c = best[0]
    x = v[c["key"]]
    return f"May be seen from {c['name']}" + (f", look {DIRS[round((x['az'] or 0) / 22.5) % 16]}" if x.get("az") is not None else "")


def pad_when(when, tz, at=" at the pad"):
    """a launch's time for text that cannot know who reads it (the share card, the link preview's description), so no UTC: the time where
    it launches, with its zone, for a US pad (Wed, Nov 18 · 5:11 AM EST at the pad); the day there for any other pad, whose zone has no
    short name people know. The descriptions leave out " at the pad" (at=""): the zone says it, and a launch page promises under 20 KB"""
    from zoneinfo import ZoneInfo
    try:
        loc = when.astimezone(ZoneInfo(tz or "UTC"))
    except Exception:
        loc = when
    ab = loc.strftime("%Z")
    date = loc.strftime("%a, %b ") + str(loc.day)
    if ab in ("EST", "EDT", "CST", "CDT", "MST", "MDT", "PST", "PDT", "AKST", "AKDT", "HST"):
        date += " · " + f"{loc.hour % 12 or 12}:{loc.minute:02d} {'AM' if loc.hour < 12 else 'PM'} {ab}{at}"
    return date


def sun_el(lat, lon, when):
    n = when.timestamp() / 86400 + 2440587.5 - 2451545.0
    L = (280.46 + 0.9856474 * n) % 360
    g = ((357.528 + 0.9856003 * n) % 360) * D
    lam = (L + 1.915 * math.sin(g) + 0.02 * math.sin(2 * g)) * D
    eps = (23.439 - 0.0000004 * n) * D
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    gmst = (18.697374558 + 24.06570982441908 * n) % 24
    ha = (gmst * 15 + lon) * D - ra
    return math.asin(math.sin(lat * D) * math.sin(dec) + math.cos(lat * D) * math.cos(dec) * math.cos(ha)) / D


def shadow_km(s):
    return 0.0 if s >= 0 else R_EARTH * (1 / math.cos(-s * D) - 1)


def dest(lat, lon, brg, km):
    d = km / R_EARTH
    p1, l1, b = lat * D, lon * D, brg * D
    p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(b))
    l2 = l1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
    return p2 / D, ((l2 / D + 540) % 360) - 180


def ranges(model_js):
    """RANGE from src/model.js, so the page and the model never disagree."""
    m = re.search(r"var RANGE=\{([^}]*)\}", model_js)
    return {k: float(v) for k, v in re.findall(r"(\w+):([\d.]+)", m.group(1))} if m else {}


# the page's rule (distTxt in src/app.js): whole miles and whole kilometres, rounded half up like Math.round
def mi(km):
    return f"{int(km * 0.621371 + 0.5):,} mi ({int(km + 0.5):,} km)"


def sky_note(f, when, rng):
    """Plain sentences about what the light allows for this launch, from the pad's sun at liftoff and the sun on the rocket a few minutes up.
    None when the feed lacks what it needs."""
    r = sky_reach(f, when, rng)
    return r[0] if r else None


def sky_reach(f, when, rng):
    """sky_note's sentences and the distance in km they quote for this light (how far such a launch is usually seen), or None"""
    pad = f.get("pad") or {}
    lat, lon, az = pad.get("lat"), pad.get("lon"), f.get("az")
    if not all(isinstance(x, (int, float)) for x in (lat, lon)) or not rng:
        return None
    s0 = sun_el(lat, lon, when)
    out = []
    if s0 > 0:
        reach = rng.get("day", 200)
        out.append(f"Liftoff is in daylight at the pad. Against a bright sky a rocket shows only as a faint white trail or a small bright dot, so daylight, "
                   f"not distance, is what makes it hard to see: it is easy to spot within about {mi(rng.get('day', 200))}, and farther away only in a very clear "
                   "sky, low in the direction of the pad.")
    else:
        rising = sun_el(lat, lon, when + timedelta(minutes=20)) > s0
        when_word = "before sunrise" if rising else "after sunset"
        lit = False
        if isinstance(az, (int, float)) and f.get("v") not in ("NS", "SUB"):
            # about four minutes up a typical orbital rocket is near 150 km high and 400 km downrange
            rl, ro = dest(lat, lon, az, 400)
            lit = 150 > shadow_km(sun_el(rl, ro, when + timedelta(minutes=4))) + 3
        reach = rng.get("lit", 950) if lit else rng.get("glowTwilight", 150) if s0 > -6 else rng.get("nightFirst", 400)
        if lit:
            out.append(f"Liftoff is {when_word} at the pad, and the rocket should climb high enough to reach sunlight while the ground below is dark. "
                       f"Sunlit exhaust can glow against the darker sky, the view people have reported from as far as about {mi(rng.get('lit', 950))}.")
        elif s0 > -6:
            out.append(f"Liftoff is in twilight at the pad ({when_word}). The sky is still bright, so the engine flame shows only to people fairly close, within about {mi(rng.get('glowTwilight', 150))}.")
        else:
            out.append(f"Liftoff is in the dark at the pad. You would see the engine flame, which fades quickly with distance: people usually see it from within about {mi(rng.get('nightFirst', 400))}.")
    if isinstance(az, (int, float)) and f.get("azq") == "guess":
        # a Starlink group outside the shell table (docs/STARLINK_SHELLS.md): no shell is assumed, so no direction is promised
        out.append("Its direction is an estimate: which way this Starlink group flies is not in our table yet, so the view uses a neutral heading.")
    elif isinstance(az, (int, float)):
        out.append(f"It should head {DIRS[round(az / 22.5) % 16]} from the pad. We guess the heading from the target orbit, so the real path can differ.")
    return out, reach


def ordinal(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def late_by(f, changes):
    """seconds a launch moved later in the 12 hours before its liftoff, from our change log (the moves newest last, back to the first of
    them in that span), or 0. A port of loadChanges in src/app.js: change the two together"""
    try:
        t = datetime.fromisoformat(str(f.get("utc")).replace("Z", "+00:00"))
    except ValueError:
        return 0
    was = None
    for c in reversed(changes or []):
        if c.get("k") not in ("slip", "scrub") or not c.get("from") or not c.get("to"):
            continue
        try:
            at = datetime.fromisoformat(c["at"].replace("Z", "+00:00"))
            fr = datetime.fromisoformat(c["from"].replace("Z", "+00:00"))
            to = datetime.fromisoformat(c["to"].replace("Z", "+00:00"))
        except (KeyError, ValueError, AttributeError):
            break
        if (t - at).total_seconds() > 12 * 3600 or not to > fr:
            break
        was = fr
    d = (t - was).total_seconds() if was else 0
    return d if d >= 60 else 0


def dur_text(s):
    """2 min 36 s, 1 h 5 min, 40 s (a port of durText in src/app.js)"""
    s = round(abs(s))
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return f"{h} h" + (f" {m} min" if m else "") if h else f"{m} min" + (f" {x} s" if x else "") if m else f"{x} s"


def cd_text(s, st=None):
    """the countdown's words, as launch.js writes them (written at build time so the first paint is close; the script corrects it)"""
    s = round(s)
    if s > 0:
        d, h, m = s // 86400, s % 86400 // 3600, s % 3600 // 60
        x = "Liftoff in " + (f"{d} {'days' if d > 1 else 'day'} {h} h" if d else f"{h} h {m:02d} min" if h else f"{m} min {s % 60:02d} s")
        return x + (", time to be confirmed" if st == "tbd" else "")
    a = round(-s / 60)
    return "Liftoff now" if a < 1 else f"Launched {a} {'minutes' if a > 1 else 'minute'} ago" if a < 90 else f"Liftoff was {round(a / 60)} hours ago"


def summary(f, kind, pname, utc_txt):
    """A plain mission summary built only from the feed's own fields (Launch Library's description is not in the feed)"""
    pad = f.get("pad") or {}
    padn, padfull = pad.get("n") or "", pad.get("full") or ""
    loc = padfull[len(padn):].lstrip(", ") if padn and padfull.startswith(padn) else ""
    where = f"from {padn}" + (f" in {loc}" if loc else "") if padn else "from a pad not announced yet"
    s = []
    pl = "an undisclosed payload" if undisclosed(f.get("mis")) else f["mis"]
    if kind == "past":
        s.append(f"{f['veh']} launched {pl} for {pname} {where}, {utc_txt}.")
    elif f.get("st") == "flight":
        s.append(f"{f['veh']} launched {pl} for {pname} {where}, {utc_txt}, and is in flight.")
    else:
        s.append(f"{f['veh']} is set to launch {pl} for {pname} {where}, {utc_txt}" + (", a time still to be confirmed." if f.get("st") == "tbd" else "."))
    orbit, mt = f.get("orbit"), f.get("mt")
    if f.get("v") in ("NS", "SUB"):
        s.append("It is a suborbital flight: up into space and back down, not into orbit.")
    elif orbit and orbit != "To be announced":
        s.append(f"Target orbit: {orbit}.")
    if isinstance(mt, str) and mt:
        s.append(f"Mission type: {mt}.")
    b = f.get("bst")
    if isinstance(b, dict) and b.get("sn"):
        fl = b.get("fl")
        s.append(f"The first stage is booster {b['sn']}" + (f", on its {ordinal(fl)} flight." if isinstance(fl, int) and fl > 0 else "."))
    if isinstance(f.get("n"), int) and f["n"] > 0:
        s.append(f"It is {pname}'s {ordinal(f['n'])} launch.")
    return " ".join(x.replace(" - ", " ") for x in s)


# ---------------------------------------------------------------- page parts
def when_lines(when, tzname, when_text):
    utc = when.strftime("%a, %b ") + str(when.day) + " · " + f"{when.hour % 12 or 12}:{when.minute:02d} {'AM' if when.hour < 12 else 'PM'} UTC"
    local = when_text(when, tzname) if tzname and tzname != "UTC" else None
    return utc, local


NASA_PHOTOS = {}  # set by build.py from data/nasa.json: launch id to a photo from NASA's Image and Video Library


def _nasa_fig(ph, e):
    """one saved NASA photo as a figure with its credit and its page in NASA's library, or "" when its record is not a saved photo"""
    if not isinstance(ph, dict) or not isinstance(ph.get("img"), list) or len(ph["img"]) != 3 or not str(ph["img"][0]).startswith("nasa/m-"):
        return ""
    src, w, h = ph["img"]
    title = ph.get("title")
    return (f'<figure class="ph"><img src="/{e(src)}" width="{int(w)}" height="{int(h)}" alt="{e(title or "A NASA photo of the mission")}"'
            + (' lang="en"' if title else "") + ' loading="lazy" decoding="async">'
            f'<figcaption>' + (f'<span lang="en">{e(title)}</span> ' if title else "") + f'Photo: {e(ph.get("credit") or "NASA")}, '
            f'<a href="{e(ph.get("page") or "https://images.nasa.gov/")}" target="_blank" rel="noopener">NASA Image and Video Library</a>.</figcaption></figure>')


def nasa_photo(f, e):
    """a NASA launch's mission photo (saved at build time), with its credit and a link to it, and up to two more in a small gallery
    (public domain photos with no copyright notice, scripts/fetch_nasa.py); nothing for other launches"""
    ph = NASA_PHOTOS.get(f.get("id")) if f.get("prov") == "nasa" else None
    first = _nasa_fig(ph, e)
    if not first:
        return ""
    more = [x for x in (_nasa_fig(m, e) for m in (ph.get("more") or [])[:2]) if x]
    return first + ('<h2>More photos</h2><div class="gal">' + "".join(more) + "</div>" if more else "") + "\n"


def astro_link(f, when, ctx, room=False):
    """Share to Astro: the link format astroShare in app.js makes (astro-app's /app/share reads launch, title, utc and url, and keeps url only
    on https://astroradar.io/). Astro then sends it to a chat as a message, or opens a plan called Watch and the title, the time filled in.
    With room=True (Phase 16 D1, Talk about it on Astro) the same link carries room=1: it asks Astro to open the launch's room (docs/ASTRO-ROOMS-SPEC.md);
    until Astro reads it, it is the same share. Radar hosts nothing and shows no Astro activity."""
    pid, iso = f["id"], when.strftime("%Y-%m-%dT%H:%M:%SZ")
    return (f"{ctx['astro']}/app/share?launch={ctx['q'](pid)}&title={ctx['q'](page_title(f))}&utc={ctx['q'](iso)}"
            f"&url={ctx['q'](SITE + '?launch=' + pid)}" + ("&room=1" if room else ""))


IND = ("Astro Radar is independent and is not affiliated with, endorsed by or sponsored by any launch provider or space agency shown here. "
       "Logos and names are trademarks of their owners, shown only to identify the launch provider.")
# One navigation for the whole site (the main page's header and tab bar are written from the same lists by build.py): four jobs in this
# order, the same names on a phone's bottom bar and a desktop's top bar, and one More menu for the rest. docs/FLOW.md has the map.
NAV = (("next", "/", "Next"), ("launches", "/#launches", "Launches"), ("go", "/guide/", "Go watch"), ("now", "/live/", "Space now"), ("academy", "/academy/", "Academy"),
       ("astro", "/astro/", "Astro"))
MORE = (("logbook", "/logbook/", "Your launches"), ("week", "/week/", "This week"), ("providers", "/provider/", "Providers"), ("map", "/map/", "Launch sites map"), ("compare", "/compare/", "Compare rockets"),
        ("stats", "/stats/", "Launch statistics"), ("sky-events", "/sky-events/", "Sky events"), ("satellites", "/satellites/", "Satellites tonight"), ("missions", "/missions/", "Missions now"), ("tonight", "/tonight/", "What was that in the sky?"), ("about", "/about/", "About"), ("privacy", "/privacy/", "Privacy"),
        ("data", "/data/", "Data sources"))
# which job a page belongs to (its tab is marked current there); pages in More are marked in More
SECTION = {"launch": "launches", "archive": "launches", "week": "launches", "providers": "launches", "guide": "go", "see": "go", "cape": "go", "spacecoast": "go", "vandenberg": "go",
           "starbase": "go", "pad": "go", "ksc": "go", "live": "now", "news": "now"}
CHEV = '<svg width="12" height="12" viewBox="0 0 16 16" aria-hidden="true"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


# One navigation's look, the same on every page (launch.css, and build.py puts it at the end of the main page's style block): the top bar's
# links over 900 px, a phone's bottom bar and its More sheet under it, the way back above a title, the footer's two lists. Colors are the
# palette's (tests/palette.cjs): --bar #03050B, --surface-2 #0B1228, the text colors and --cool.
# Targets (tests/audit.cjs, WCAG 2.5.8 and the site's 44 px rule on phones): a link that is a list row's or a short paragraph's whole
# point gets a hit area 44 px tall from an ::after centred on it, so nothing moves; links inside sentences keep their size, as 2.5.8 allows.
A11Y_CSS = """
.slip{margin:6px 0 0;font-size:16px;color:var(--fg-2)}
.fl li>a,.nl li>a,.ul li>a,.ul .t>a,.cred a,.facts dd>a,.trust li>a,main p>a:only-child{position:relative}
.fl li>a::after,.nl li>a::after,.ul li>a::after,.ul .t>a::after,.cred a::after,.facts dd>a::after,.trust li>a::after,main p>a:only-child::after{content:"";position:absolute;left:0;right:0;top:50%;height:44px;transform:translateY(-50%)}
/* a focused link never lands under the phone's bottom bar (WCAG 2.4.11): the browser keeps this much room below it when it scrolls one
   into view, as the main page does */
@media (max-width:900px){html{scroll-padding-bottom:calc(88px + env(safe-area-inset-bottom,0px))}}
/* Skip to content (WCAG 2.4.1): the first thing Tab reaches on every page, out of sight until it has focus, 44 px tall when shown */
.skip{position:fixed;left:12px;top:8px;z-index:200;display:flex;align-items:center;min-height:44px;padding:0 18px;border-radius:12px;background:var(--btn);color:#fff;font-size:16px;font-weight:600;text-decoration:none;transform:translateY(-200%)}
.skip:focus{transform:none}
@media (prefers-reduced-motion:no-preference){.skip{transition:transform .2s}}
"""

FLOW_CSS = """
.srch{display:inline-flex;align-items:center;justify-content:center;flex:none;width:44px;height:44px;border-radius:12px;color:var(--fg-2)}
.srch:hover,.srch:focus-visible{color:var(--fg)}
@media (max-width:900px){.srch{display:none}}
@media (min-width:901px){.tmore-p .srch-m,.nmore-p .srch-m{display:none}}
/* first visit test (Phase 19 A3, docs/FIRST_VISIT.md): where the bottom bar shows, the footer does not list its six links again (the More row stays) */
@media (max-width:900px){.foot-col[aria-label="Astro Radar"],.fnav[aria-label="Astro Radar"]{display:none}}
/* one navigation (launch_pages.FLOW_CSS) */
.tabbar{display:none}
.crumb{display:inline-flex;align-items:center;gap:6px;min-height:44px;color:var(--fg-2);font-size:15px;font-weight:500;text-decoration:none}
.crumb:hover{color:var(--fg)}
.crumb::before{content:"";width:8px;height:8px;border:solid currentColor;border-width:0 0 1.6px 1.6px;transform:rotate(45deg);margin:0 2px 0 4px}
.crumb+h1,.crumb+.kick{margin-top:4px}
@media (max-width:900px){
.tnav,.nav-links,.nav-r .nmore{display:none!important}
.tabbar{display:block;position:fixed;top:auto;left:0;right:0;bottom:0;z-index:60;background:#03050B;border:0;box-shadow:0 -1px 0 rgba(150,175,255,.14);
 padding:0 env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px);backdrop-filter:none;-webkit-backdrop-filter:none}
.tabbar::before,.tabbar::after{display:none}
.tabbar .tabbar-in{display:flex;gap:0;margin:0;max-width:none;padding:0 4px;overflow:visible}
.tabbar .ptab{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:58px;padding:0 2px;
 font-size:13px;font-weight:500;letter-spacing:0;text-transform:none;line-height:1.1;color:var(--fg-2);white-space:nowrap;text-decoration:none;background:none;position:relative}
.tabbar .tb-more{display:block;padding:0}
.tb-more>summary{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:58px;list-style:none;cursor:pointer;color:var(--fg-2)}
.tb-more>summary::-webkit-details-marker{display:none}
.tabbar .ptab .ico{opacity:.8;color:inherit}
.tabbar .ptab:active{transform:none}
.tabbar .ptab[aria-current],.tb-more>summary[aria-current],.tb-more[open]>summary{color:var(--fg)}
.tabbar .ptab[aria-current] .ico,.tb-more>summary[aria-current] .ico{opacity:1;color:var(--cool)}
.tabbar .ptab[aria-current]::before{content:"";position:absolute;top:0;left:22%;right:22%;height:2px;border-radius:0 0 2px 2px;background:var(--cool)}
.tb-sheet{position:fixed;right:max(8px,env(safe-area-inset-right,0px));bottom:calc(66px + env(safe-area-inset-bottom,0px));z-index:61;min-width:240px;display:grid;padding:6px;
 border-radius:14px;background:#0B1228;box-shadow:0 -10px 32px rgba(0,0,0,.55),inset 0 0 0 1px rgba(150,175,255,.12)}
.tb-sheet a{display:flex;align-items:center;min-height:48px;padding:0 14px;border-radius:10px;color:var(--fg-2);font-size:16px;font-weight:500;text-decoration:none;white-space:nowrap}
.tb-sheet a[aria-current]{color:var(--fg);background:rgba(124,152,255,.12)}
body{padding-bottom:calc(58px + env(safe-area-inset-bottom,0px))}
}
@media (max-width:360px){.tabbar .ptab,.tb-more>summary{font-size:12px}}
/* seven items (Academy): two word labels wrap onto two lines, so every name stays as it is and each item has 44 px or more at 320 px */
@media (max-width:420px){.tabbar .tabbar-in{padding:0}.tabbar .ptab{letter-spacing:-.015em}.tabbar .ptab{white-space:normal;text-align:center;justify-content:flex-start;padding:7px 1px 0}.tabbar .ptab.tb-more{padding:0}.tb-more>summary{justify-content:flex-start;padding-top:7px;min-height:65px}body{padding-bottom:calc(65px + env(safe-area-inset-bottom,0px))}}
.ti{display:block;width:22px;height:22px;background:currentColor;-webkit-mask:var(--ti) center/contain no-repeat;mask:var(--ti) center/contain no-repeat}
.t-next .ti{--ti:url(/icons/next.svg)}.t-launches .ti{--ti:url(/icons/launches.svg)}.t-go .ti{--ti:url(/icons/go.svg)}.t-now .ti{--ti:url(/icons/now.svg)}.t-academy .ti{--ti:url(/icons/academy.svg)}.t-astro .ti{--ti:url(/icons/astro.svg)}.t-more .ti{--ti:url(/icons/more.svg)}
/* a launch row's own page, beside the button that opens the row (app.js) */
.row .r-head{padding-right:52px}
.row .r-pg{position:absolute;right:0;top:calc(50% - 22px);z-index:2;width:44px;height:44px;display:flex;align-items:center;justify-content:center;border-radius:10px;color:var(--fg-2)}
.row.open .r-pg{top:14px}
.row .r-pg:hover{color:var(--fg);background:rgba(124,152,255,.12)}
/* the hero says one thing about its launch: once it is live, the LIVE badge (not Next launch, not Go for launch) */
#heroLive:not([hidden])~#heroStatus,.hero-top #heroStatus.s-go{display:none}
#heroKicker{display:none}.hero.pick #heroKicker{display:inline-flex}
/* on a phone the LIVE badge has a line of its own, so its minutes ticking up never wrap it there one moment and not the next (a 0.084 layout shift) */
@media (max-width:600px){.hero-top:has(>#heroLive:not([hidden]))::before{content:"";order:1;flex-basis:100%;height:0}.hero-top>#heroLive,.hero-top>#heroStatus{order:2}}
/* an open More menu closes with a tap anywhere else (a layer under the menu that belongs to its summary, so no script is needed) */
.tmore[open]>summary::before,.nmore[open]>summary::before{content:"";position:fixed;inset:0;z-index:4;cursor:default}
.tb-more[open]>summary::before{content:"";position:fixed;left:0;right:0;top:0;bottom:calc(58px + env(safe-area-inset-bottom,0px));z-index:0;cursor:default}
/* the LIVE badge in a row is small text: never under 13 px (the 700 px rule lifts it on wider screens only) */
.live-badge{font-size:var(--t-xs)}
/* wide screens: lists and cards use the width in columns (paragraphs keep their 68 characters); they were capped at 880 px, leaving half of a
   2560 px screen empty */
@media (min-width:1100px){
main.info>.fl,main.info>.ul,main.info>ul.hub,main.info>.spots,main.info>ol.spots{max-width:none;grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}
main.info>.hub:not(.pads){grid-template-columns:repeat(3,minmax(0,1fr))}
}
/* a launch page: Watch is the one button; the rest are quiet links in a row (the same size, so nothing moves) */
.lp-head .acts .btn:not(.pri){background:none;box-shadow:none;border-color:transparent;color:var(--fg-2);text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(169,178,208,.4)}
.lp-head .acts .btn:not(.pri):hover{color:var(--fg)}
/* the footer's two lists, each with its name before it */
.fnav{align-items:center}.fnav .fnl{min-width:96px;font-size:14px;font-weight:600;color:var(--fg-3)}
.lv-src{margin-top:32px}.lv-src>summary{display:inline-flex;align-items:center;min-height:44px;cursor:pointer;font-weight:600;color:var(--fg-2)}
/* Go watch: the places and the pads */
.hub{list-style:none;margin:12px 0 8px;padding:0;display:grid;gap:8px}
.hub a{display:grid;gap:2px;min-height:44px;padding:12px 16px;border-radius:12px;background:#0B1228;text-decoration:none;color:var(--fg)}
.hub a b{font-size:17px;font-weight:600}.hub a span{color:var(--fg-2);font-size:15px}.hub a:hover{background:rgba(124,152,255,.12)}
@media (min-width:700px){.hub.pads{grid-template-columns:1fr 1fr}}
/* Space now: Live and News, one switch */
.sw2{display:flex;gap:4px;margin:4px 0 0;padding:4px;border-radius:12px;background:#0B1228;width:max-content;max-width:100%}
.sw2 a{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:9px;color:var(--fg-2);font-size:16px;font-weight:500;text-decoration:none}
.sw2 a[aria-current]{color:var(--fg);background:rgba(124,152,255,.16)}
"""

# the bottom bar's icons (FLOW_CSS uses them as masks, so they take the text color): simple line drawings, written next to the pages
TAB_ICONS = {'academy': "<path d='M4 9c4-2 8-2 12 1 4-3 8-3 12-1v16c-4-2-8-2-12 1-4-3-8-3-12-1z'/><path d='M16 10v16'/>", 'next': "<path d='M3 25h26M7 25a9 9 0 0 1 18 0'/><path d='M11 25c1.5-5 4.5-9 9.5-12'/><circle cx='21.5' cy='11.5' r='2.4' fill='#000'/>", 'launches': "<rect x='5' y='7' width='22' height='20' rx='3'/><path d='M5 13h22M11 4v5M21 4v5'/><path d='M16 16c1.4 1.2 2 2.6 2 4.4V23h-4v-2.6c0-1.8.6-3.2 2-4.4Z' fill='#000' stroke-width='1'/>", 'go': "<path d='M16 4a8.5 8.5 0 0 0-8.5 8.5C7.5 19 16 27 16 27s8.5-8 8.5-14.5A8.5 8.5 0 0 0 16 4Z'/><circle cx='16' cy='12.5' r='3'/>", 'now': "<circle cx='16' cy='16' r='5.5'/><ellipse cx='16' cy='16' rx='13' ry='4.6' transform='rotate(-24 16 16)'/>", 'astro': "<path d='M6 6.5h20a2.5 2.5 0 0 1 2.5 2.5v11a2.5 2.5 0 0 1-2.5 2.5H14l-6 4.5V22.5H6A2.5 2.5 0 0 1 3.5 20V9A2.5 2.5 0 0 1 6 6.5Z'/><path d='M11 13h10M11 17h6'/>", 'more': "<circle cx='8' cy='16' r='2' fill='#000'/><circle cx='16' cy='16' r='2' fill='#000'/><circle cx='24' cy='16' r='2' fill='#000'/>"}


def write_icons(dist):
    (dist / "icons").mkdir(parents=True, exist_ok=True)
    for k, body in TAB_ICONS.items():
        (dist / "icons" / (k + ".svg")).write_text("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32' fill='none' stroke='#000' stroke-width='2' "
                                                   "stroke-linecap='round' stroke-linejoin='round'>" + body + "</svg>\n", encoding="utf-8")


def _family(cls, page):
    """Phase 11: a page family (sp: Space now, Live, News, Missions, Sky events) marks its main with a class that gives it its own accent (the Space now block in SIMPLE_CSS)"""
    def wrapped(*a, **k):
        return page(*a, **k).replace('<main class="info"', '<main class="info %s"' % cls, 1)
    return wrapped


def space_switch(here):
    """Space now's four pages (Live, News, Missions, Sky events), one tap apart; Phase 12 M3 added the last two"""
    return ('<nav class="sw2" aria-label="Space now">' + "".join(f'<a href="{u}"' + (' aria-current="page"' if k == here else "") + f">{t}</a>"
            for k, u, t in (("live", "/live/", "Live"), ("news", "/news/", "News"), ("missions", "/missions/", "Missions"), ("sky-events", "/sky-events/", "Sky events"))) + "</nav>\n")

def _href(k, u, main):
    """on the main page the two jobs on it switch its sections (app.js), and the rest are relative like its other links"""
    if not main:
        return f'href="{u}"'
    if k == "next":
        return 'href="#top" data-tab="sky" data-top="1"'
    if k == "launches":
        return 'href="#launches" data-tab="launches"'
    return f'href="{u[1:]}"'


def _cur(k, here):
    return ' aria-current="page"' if k == (SECTION.get(here, here)) else ""


def nav_links(here="", main=False):
    """the top bar's four jobs (a desktop shows them; a phone has the bottom bar instead)"""
    return "".join(f'<a {_href(k, u, main)}{_cur(k, here)}>{t}</a>' for k, u, t in NAV)


SEARCH_ICON = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m13 13 4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
SEARCH_BTN = f'<a class="srch" href="/search/" aria-label="Search">{SEARCH_ICON}</a>'  # over 900 px; a phone has Search in More (search_site.py, src/search.js)


def more_links(here="", main=False):
    # the first item is Search (a phone has no search button in its header), the last the quiet language switch: es_site.py points it at this page's twin (Español here, English on /es/)
    return '<a class="srch-m" href="/search/">Search</a>' + "".join(f'<a {_href(k, u, main)}{_cur(k, here)}>{t}</a>' for k, u, t in MORE) + LANG_LINK


LANG_LINK = '<a class="lang" data-lang href="/es/" hreflang="es" lang="es">Español</a>'


def tab_bar(here="", main=False):
    """A phone's bottom bar on every page: the four jobs and More (a plain details element, no script), fixed at the foot of the screen;
    over 900 px wide it is hidden and the top bar does the same. Its icons are CSS masks in FLOW_CSS, so a page carries none of their markup."""
    ico = lambda k: '<i class="ti" aria-hidden="true"></i>'
    more_cur = any(k == here for k, u, t in MORE)
    return ('<nav class="tabbar" aria-label="Sections"><div class="tabbar-in">'
            + "".join(f'<a class="ptab t-{k}" {_href(k, u, main)}{_cur(k, here)}>{ico(k)}<span>{t}</span></a>' for k, u, t in NAV)
            + '<details class="ptab tb-more t-more"><summary' + (' aria-current="page"' if more_cur else '') + f'>{ico("more")}<span>More</span></summary>'
            + f'<div class="tb-sheet">{more_links(here, main)}</div></details></div></nav>\n')


# "Tell us what broke" (Phase 19 C3): a new GitHub issue with a short template filled in through the address (no form, nothing stored here,
# no file under .github); the same contact as the About page. It needs a GitHub account, which the issue page asks for itself.
BROKE_URL = ("https://github.com/SergiusCommodus/astro-radar/issues/new?title=" + urllib.parse.quote("Something broke: ")
             + "&body=" + urllib.parse.quote("Page (its address):\n\nWhat you did:\n\nWhat happened, and what you expected:\n\n"
                                            "Phone or computer, and which browser:\n"))
BROKE = '<a href="/broke/">Tell us what broke</a>'   # short on every page (the launch pages' 23 KB budget); /broke/ holds the template


def broke_page(dist, ctx):
    """/broke/: what helps in a report, and one button to a new GitHub issue with that template filled in; noindex, out of the sitemap"""
    e = html.escape
    import info_pages
    body = ('<p class="sub">Something on Astro Radar looks wrong or does not work? Tell us on GitHub, where the site is built. '
            'It needs a GitHub account.</p>\n<h2>What helps</h2>\n<ul class="fl"><li>The page\'s address</li><li>What you did</li>'
            '<li>What happened, and what you expected</li><li>Phone or computer, and which browser</li></ul>\n'
            f'<p><a class="btn pri" href="{e(BROKE_URL, quote=True)}" target="_blank" rel="noopener noreferrer">Open an issue on GitHub</a></p>\n'
            '<p class="muted">The button opens GitHub with these four lines ready to fill in. A launch time or name that is wrong: '
            '<a href="/corrections/">Corrections</a>.</p>\n')
    out = dist / "broke"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(info_pages.page("broke", "Tell us what broke", "Report something broken on Astro Radar.", body, ctx,
                                                     head='<meta name="robots" content="noindex">\n'), encoding="utf-8")


def site_footer(here="", ind=IND):
    """The footer of every page on launch.css, the same as the main page's: the four jobs, then More, the independence line and the credit."""
    return (f'<footer><nav class="fnav" aria-label="Astro Radar"><span class="fnl">Astro Radar</span>{nav_links(here)}</nav>'
            f'<nav class="fnav" aria-label="More from Astro Radar"><span class="fnl">More</span>{more_links(here)}</nav><p>{ind}</p>'
            '<p><a href="/">Astro Radar</a> · Launch data from <a href="https://thespacedevs.com/llapi" target="_blank" rel="noopener">Launch Library 2</a> · <a href="/feed/">Feeds</a> · ' + BROKE + '</p></footer>\n')


def pad_link(pad, text, ctx):
    """the pad's name, linked to its pad page when it has one"""
    slug = __import__("calendar_feeds").pad_slug(pad) if (pad or {}).get("n") else ""
    return f'<a href="/pad/{html.escape(slug)}/">{html.escape(text)}</a>' if slug and slug in (ctx.get("padpages") or ()) else html.escape(text)


def crumb(href, label):
    """the way back up, above a page's title: the section the page sits in (its arrow is CSS, FLOW_CSS)"""
    return f'<a class="crumb" href="{href}">{label}</a>\n'


SKIP = '<a class="skip" href="#main">Skip to content</a>'  # the first focusable thing on every page; its target is the page's <main id="main">


def top_nav(here=""):
    """The header of every page on launch.css, the same as the main page's: the brand (home), the four jobs and More on a desktop, the brand
    alone on a phone, whose bottom bar (tab_bar) carries the same items. More is a plain details element: no script."""
    return (SKIP + '<header class="top"><a class="brand" href="/"><img src="/mark.svg" width="28" height="28" alt="">Astro Radar</a>'
            '<nav class="tnav" aria-label="Astro Radar">' + nav_links(here)
            + '<details class="tmore"><summary>More' + CHEV + '</summary><div class="tmore-p">' + more_links(here) + "</div></details></nav>"
            + SEARCH_BTN + '<script src="/search.js" defer></script>'
            + ("" if here == "signin" or not AUTH else _auth.slot(AUTH) + '<script src="/account.js" defer></script>') + "</header>\n"
            + tab_bar(here))


AUTH = None  # sign in (auth.py): set by build_pages from the build's helpers; None keeps every page as it was
import auth as _auth
import alerts as _alerts

AREAS = []  # assets/earth/areas/areas.json, read by build_pages


def _km(a1, o1, a2, o2):
    p1, p2, dp, dl = math.radians(a1), math.radians(a2), math.radians(a2 - a1), math.radians(o2 - o1)
    return 2 * 6371 * math.asin(math.sqrt(math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))


def area_of(pad):
    """the launch area (assets/earth/areas/, NASA GIBS, one clear day) nearest the pad, if the pad is within 70 km of its centre"""
    if not (isinstance(pad.get("lat"), (int, float)) and isinstance(pad.get("lon"), (int, float))):
        return None
    best = min(AREAS, key=lambda a: _km(pad["lat"], pad["lon"], a["lat"], a["lon"]), default=None)
    return best if best and _km(pad["lat"], pad["lon"], best["lat"], best["lon"]) <= 70 else None


def area_map(f):
    """Where it launches: the pad's area seen from space (a still NASA satellite picture, 256 km across, north up) with the pad marked.
    An inline SVG, so the mark needs no inline style (the launch pages' policy allows none); nothing when no area covers the pad."""
    pad = f.get("pad") or {}
    a = area_of(pad)
    if not a:
        return ""
    s = a["s"]  # south, west, north, east
    x = (pad["lon"] - s[1]) / (s[3] - s[1]) * 1024
    y = (s[2] - pad["lat"]) / (s[2] - s[0]) * 1024
    day = datetime.strptime(a["d"], "%Y-%m-%d")
    name = e(pad.get("n") or "The pad")
    # the picture is an <img loading="lazy"> under the SVG ring (an SVG <image> cannot wait), so a page whose map sits in a closed
    # fold no longer downloads 100 to 200 KB the reader may never open (Phase 18 H1)
    return (f'<figure class="amap"><div class="amw"><img src="/earth/areas/{e(a["k"])}.webp" width="1024" height="1024" loading="lazy" decoding="async" alt="">'
            '<svg viewBox="0 0 1024 1024" role="img" aria-label="' + name + ' marked on a satellite picture of the area">'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="26" fill="none" stroke="#fff" stroke-width="4"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="#fff"/></svg></div>'
            f'<figcaption><b>Where it launches.</b> {name}, ringed, seen from space: NASA {e(a["src"])}, '
            f'{day.strftime("%b")} {day.day}, {day.year}, about 256 km across, north up.</figcaption></figure>\n')


def pn_links(f, ctx):
    """the launches before and after this one (upcoming launches in time order; a flown one links the next launch), so a page never ends"""
    prev, nxt = (ctx.get("nbr") or {}).get(f["id"], (None, None))
    out = ""
    for cls, lab, g in (("prev", "Earlier", prev), ("next", "Next launch", nxt)):
        if g:
            out += (f'<a class="{cls}" href="/launch/{e(g["id"])}/"><span>{lab}</span>'
                    f'<b>{e(short_name(g.get("mis"), g.get("veh")))}</b><i>{e(g.get("veh") or "")}</i></a>')
    return f'<nav class="pn" aria-label="Other launches">{out}</nav>\n' if out else ""


def learn_line(f, kind):
    """Astro Academy: the lessons this launch is a real example of (an upcoming launch only); a landing lesson only when the feed has a landing"""
    if kind != "up":
        return ""
    ls = [("countdown", "Countdown and liftoff"), ("max-q", "Max Q"), ("staging", "MECO and staging")]
    if f.get("land"):
        ls.append(("landing", "Booster landing"))
    ls.append(("orbit", "Reaching orbit"))
    return ('<nav class="learn" aria-label="Astro Academy"><span>Learn how a launch works</span> '
            + " ".join(f'<a href="/academy/{s}/">{t}</a>' for s, t in ls) + "</nav>\n")


def astro_block(f, when, kind, ctx, share):
    """Watch it with friends: what Share to Astro does for this launch, in Astro's own terms; only before liftoff (a plan needs a time to come)."""
    if kind != "up" or f.get("st") == "flight" or when <= ctx["now"]:
        return ""
    t = e(page_title(f))
    tbd = " The time is still to be confirmed, so check it again before the day." if f.get("st") == "tbd" else ""
    return ('<section class="astro-b"><h2>Watch it with friends</h2>'
            f"<p>Send {t} to a group chat on Astro, or make it a plan: Astro opens a new plan called Watch {t} with the day and time "
            f"filled in, for a group or a friend.{tbd}</p>"
            f'<div class="acts"><a class="btn pri" href="{e(share)}" target="_blank" rel="noopener">Make it a plan on Astro<small>Opens Astro in a new tab</small></a>'
            '<a class="btn" href="/astro/">How it works</a></div>'
            "<p class=\"muted\">Astro asks you to sign in first, then brings you back to this launch. It gets only the launch's name, time and "
            "link, and only when you press the button. Astro is for people 18 and older.</p></section>\n")


# ---------------------------------------------------------------- Look Up (docs/LOOKUP.md): the trust strip, the change log, the Look Up
# card, the sonic boom note and launch day mode. Every line comes from the feed, providers.json or our own change log (changes.json,
# scripts/changelog.py); a field the feed does not have is said plainly, never filled in.
NP = {"SEC": "to the second", "MIN": "to the minute", "HR": "to the hour", "DAY": "to the day", "M": "to the month",
      "Q1": "to the quarter", "Q2": "to the quarter", "Q3": "to the quarter", "Q4": "to the quarter", "H1": "to the half year",
      "H2": "to the half year", "Y": "to the year", "NEC": "to the decade"}


def confidence(f):
    """(word, detail) for how sure the launch time is: Launch Library's net_precision (the feed's np) and status"""
    np_ = f.get("np")
    exact = np_ in ("SEC", "MIN")
    if exact and f.get("st") in ("go", "hold", "flight"):
        return "Confirmed", f"Time set {NP[np_]}"
    if exact:
        return "Not yet confirmed", f"Time set {NP[np_]}, waiting for the provider to confirm"
    if np_ in NP:
        return "Estimated", f"Time known only {NP[np_]}"
    return "Not given", "The feed does not say how exact the time is"


def _hm(sec):
    sec = int(abs(sec))
    h, m = divmod(sec // 60, 60)
    d, h = divmod(h, 24)
    out = (f"{d} d " if d else "") + (f"{h} h " if h else "") + (f"{m} min" if m or not (d or h) else "")
    return out.strip()


def _iso(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


TM = re.compile("\x01([^|\x02]*)\\|([a-z]*)\\|([^\x02]*)\x02")


def tmark(dt, text, mode="dt"):
    """a marker for a time inside text that is escaped later; live_times turns it into a <time> launch.js shows in the visitor's zone"""
    return f"\x01{dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}|{mode}|{text}\x02"


def live_times(h):
    """escaped text with tmark markers to markup: each a <time data-local> (launch.js: the visitor's own time with its zone, UTC only in Nerd mode)"""
    return TM.sub(lambda m: f'<time datetime="{m.group(1)}" data-local="{m.group(2)}">{m.group(3)}</time>', h)


def tloc(dt, text, mode="dt"):
    return live_times(e(tmark(dt, text, mode)))


def window_text(f, when_text, mark=False):
    ws, we = _iso(f.get("ws")), _iso(f.get("we"))
    if not ws or not we or we <= ws:
        return ""
    m = tmark if mark else (lambda dt, text, mode="dt": text)
    return f"Window {m(ws, when_text(ws, 'UTC').split(' · ')[-1], 't')} to {m(we, when_text(we, 'UTC').split(' · ')[-1], 't')} ({_hm((we - ws).total_seconds())})"


def change_line(c, when_text, mark=False):
    """one entry of the change log in words"""
    k = c.get("k")
    fr, to = _iso(c.get("from")), _iso(c.get("to"))
    if k in ("slip", "scrub") and fr and to:
        d = (to - fr).total_seconds()
        head = (f"Scrubbed, moved {_hm(d)} {'later' if d > 0 else 'earlier'}" if k == "scrub" else
                f"Moved {'later' if d > 0 else 'earlier'} by {_hm(d)}")
        m = tmark if mark else (lambda dt, text, mode="dt": text)
        return f"{head}: now {m(to, when_text(to, 'UTC'))}, was {m(fr, when_text(fr, 'UTC'))}"
    if k == "scrub":
        return "Scrubbed, back to a time to be confirmed"
    if k == "status":
        return f"Status changed: {STATUS.get(c.get('from'), c.get('from') or 'none')} to {STATUS.get(c.get('to'), c.get('to') or 'none')}"
    if k == "np":
        return f"Time now known {NP.get(c.get('to'), 'less exactly')} (was {NP.get(c.get('from'), 'not given')})"
    if k == "gone":
        return "Left the launch list"
    return ""


def event_status(changes):
    """schema.org's eventStatus for an upcoming launch and the start it moved from: a launch our change log saw slip or scrub is
    rescheduled, with the time before its last move (Google's Event documentation); else scheduled. The launch pages and the main page's
    list of upcoming launches (build.py, LD_MAIN) both use this"""
    moved = next((c for c in reversed(changes or []) if c.get("k") in ("slip", "scrub") and c.get("from") and c.get("to")), None)
    return ("https://schema.org/EventRescheduled", moved["from"]) if moved else ("https://schema.org/EventScheduled", None)


def trust_strip(f, kind, ctx, changes):
    gen = ctx.get("gen_iso") or ""
    word, detail = confidence(f) if kind == "up" else ("Flown", "This launch has flown")
    win = window_text(f, ctx["when_text"], True) if kind == "up" else ""
    n = len(changes or [])
    items = ['<li><span>Source</span><a href="https://thespacedevs.com/llapi" target="_blank" rel="noopener">Launch Library 2</a></li>',
             f'<li><span>Last checked</span>{ctx.get("generated_html") or e(ctx["generated"])}</li>',
             f'<li><span>Time</span><b class="conf c-{word.split()[0].lower()}">{e(word)}</b><i>{e(detail)}{". " + live_times(e(win)) if win else ""}</i></li>']
    if changes is not None:
        items.append(f'<li><span>Changes</span><a href="#changes">{n} seen</a></li>' if n else '<li><span>Changes</span><b>None seen</b></li>')
    return '<ul class="trust" aria-label="Where this comes from">' + "".join(items) + "</ul>\n"


def change_log(changes, ctx):
    if not changes:
        return ""
    rows = []
    for c in reversed(changes):
        line = change_line(c, ctx["when_text"], True)
        at = _iso(c.get("at"))
        if line and at:
            rows.append(f'<li>{tloc(at, ctx["when_text"](at, "UTC"))}<span>{live_times(e(line))}</span></li>')
    if not rows:
        return ""
    moves = sum(1 for c in changes if c.get("k") in ("slip", "scrub"))
    head = "Change log" if not moves else ("Moved 1 time" if moves == 1 else f"Moved {moves} times")
    return (f'<section class="chg" id="changes"><h2>{head}</h2><ol>' + "".join(rows) + "</ol>"
            '<p class="src">Seen by Astro Radar, which checks Launch Library every 30 minutes and keeps 45 days of changes. Times are in your time zone.</p></section>\n')


# who may hear a booster land back on land, from the bases' and SpaceX's own past notices (docs/LOOKUP.md section 4)
BOOM_AREAS = {"FL": "Brevard, Orange, Osceola, Indian River, Seminole, Volusia, Polk, St. Lucie and Okeechobee counties",
              "CA": "Santa Barbara, Ventura and San Luis Obispo counties",
              "TX": "Cameron County, including Brownsville and South Padre Island"}


def landing_when(f):
    """roughly when the booster lands, in minutes after liftoff, from the provider's own timeline in the feed (an entry that says landing, not a
    landing burn or the legs); None when the feed has none"""
    for item in f.get("tl") if isinstance(f.get("tl"), list) else []:
        try:
            sec, what = int(item[0]), str(item[1])
        except (TypeError, ValueError, IndexError):
            continue
        if sec > 0 and re.search(r"\blanding\b|\blands?\b", what, re.I) and not re.search(r"burn|leg|start|begin|entry", what, re.I):
            return sec
    return None


def boom_note(f):
    """the sonic boom note and, when the feed's timeline says when, roughly when the booster lands"""
    h = _boom_note(f)
    sec = landing_when(f)
    if not h or sec is None:
        return h
    m = round(sec / 60)
    return h.replace("</section>", f"<p>The provider's timeline puts the landing about {m} minute{'s' if m != 1 else ''} after liftoff.</p></section>", 1)


def _boom_note(f):
    land = f.get("land")
    if not isinstance(land, dict) or not land.get("t"):
        return ""
    t, raw_at = str(land.get("t")), str(land.get("at") or "")
    at, name = raw_at.replace("-", " "), str(land.get("n") or "").replace("-", " ")
    where = e(name or at or "a landing site")
    if t in ("RTLS",) or raw_at.upper().startswith(("LZ", "OLM")):
        area = BOOM_AREAS.get(((f.get("pad") or {}).get("st") or "").upper())
        who = (f"Past notices for landings here named residents of {area}." if area else
               "Who may hear it depends on the site; the provider's own notice for this flight will say.")
        return ('<section class="boom"><h2>Sonic boom</h2>'
                f'<p>The first stage is planned to land back on land at {where}{" (" + e(at) + ")" if at and name else ""}. A landing like this can make '
                f'one or more sonic booms a few minutes after liftoff. {who} Whether and where they are heard depends on the weather; the '
                f'provider\'s notice for this flight is the one to trust.</p></section>\n')
    if t in ("ASDS", "OCEAN", "ATL"):
        what = f"on the drone ship {where}" if t == "ASDS" else "at sea"
        return (f'<section class="boom"><h2>Sonic boom</h2><p>The first stage is planned to land {what}, far offshore. A landing that far out is '
                'not usually heard on land.</p></section>\n')
    return ""


def t_rel(sec):
    s = int(sec)
    sign = "T−" if s < 0 else "T+"
    s = abs(s)
    h, r = divmod(s, 3600)
    m, x = divmod(r, 60)
    return sign + (f"{h}:{m:02d}:{x:02d}" if h else f"{m}:{x:02d}")


def launch_day(f, when, ctx, changes):
    """within 24 hours of liftoff (at build time) the page leads with the status and the provider's timeline"""
    left = (when - ctx["now"]).total_seconds()
    if not (0 < left <= 86400) or f.get("st") == "flight":
        return ""
    scrub = next((c for c in reversed(changes or []) if c.get("k") == "scrub"), None)
    st = f.get("st")
    word = "Scrubbed" if scrub and (_iso(scrub.get("at")) or ctx["now"]) > ctx["now"] - timedelta(hours=24) else {"go": "Go", "hold": "Hold"}.get(st, "Time to be confirmed")
    cls = {"Go": "go", "Hold": "hold", "Scrubbed": "scrub"}.get(word, "tbd")
    tl = f.get("tl") if isinstance(f.get("tl"), list) else []
    rows = []
    for item in tl[:40]:
        try:
            sec, what = int(item[0]), re.sub(r"(?<=\w)-(?=\w)", " ", str(item[1]))
        except (TypeError, ValueError, IndexError):
            continue
        at = when + timedelta(seconds=sec)
        rows.append(f'<li><b class="tnum">{t_rel(sec)}</b><span>{e(what)}</span>{tloc(at, ctx["when_text"](at, "UTC").split(" · ")[-1], "t")}</li>')
    if not rows and word == "Go":
        return ""
    body = ('<ol class="tl">' + "".join(rows) + "</ol><p class=\"src\">Timeline from Launch Library 2, as the provider published it; times move with the launch.</p>"
            if rows else '<p class="muted">No timeline from the provider yet.</p>')
    return (f'<section class="lday" aria-label="Launch day"><p class="lday-k">Launch day</p><p class="lday-s s-{cls}"><i aria-hidden="true"></i>{word}</p>'
            + (f'<p class="muted">{live_times(e(change_line(scrub, ctx["when_text"], True)))}</p>' if word == "Scrubbed" else "") + body + "</section>\n")


def lookup_card(f, when, ctx, note):
    """Look Up in one line under the countdown (Part B): the ZIP box until a ZIP is known, then the verdict (lookup.js) with where to face;
    the list and how it is worked out are folded"""
    pad = f.get("pad") or {}
    if not (isinstance(pad.get("lat"), (int, float)) and isinstance(pad.get("lon"), (int, float))):
        return '<section class="lu" id="lookup"><p class="lu-v lu-none">Where to look: the pad has not been announced yet.</p></section>\n'
    data = {"id": f["id"], "v": f.get("v"), "az": f.get("az"), "utc": f.get("utc"), "st": f.get("st"), "lat": pad["lat"], "lon": pad["lon"], "n": pad.get("n") or ""}
    js = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    return ('<section class="lu" id="lookup" aria-labelledby="luT"><h2 class="sr" id="luT">Can you see it?</h2>'
            '<form class="lu-zip" id="luForm" novalidate><label for="luZip">Can you see it?</label><div class="lu-in">'
            '<input id="luZip" name="zip" inputmode="numeric" autocomplete="off" maxlength="10" pattern="\\s*[0-9]{5}([ \\-]?[0-9]{4})?\\s*" placeholder="ZIP code">'
            '<button class="btn" type="submit">Check</button></div></form>'
            '<div class="lu-out" id="luOut" aria-live="polite"></div>'
            f'<script type="application/json" id="luData">{js}</script>'
            '</section>\n')


def lookup_how(note):
    """what the light allows and how Look Up is worked out, in the launch details"""
    return ('<section class="lu-how"><h3>Seeing it</h3>' + "".join(f"<p>{e(x)}</p>" for x in (note or []))
            + '<p class="src">Look up is worked out for every second of the flight from the pad, the rocket and the heading for its target orbit '
            '(estimated, Launch Library does not publish it), the sun, and the National Weather Service forecast for your ZIP. <a href="/about/#view">How it works</a>.</p></section>\n')


def page(f, when, kind, ctx):
    """One launch page. kind is 'up' (upcoming or in flight) or 'past' (flown in the last 7 days)."""
    pid = f["id"]
    url = f"{SITE}launch/{pid}/"
    prov = ctx["providers"].get(f.get("prov")) or {}
    pname = prov.get("n") or "Launch provider"
    title = page_title(f)
    pl = "an undisclosed payload" if undisclosed(f.get("mis")) else f["mis"]
    pad = f.get("pad") or {}
    padfull = pad.get("full") or pad.get("n") or "Pad not announced yet"
    utc_txt, local_txt = when_lines(when, f.get("tz"), ctx["when_text"])
    iso = when.strftime("%Y-%m-%dT%H:%M:%SZ")
    if kind == "up":
        status = STATUS.get(f.get("st"), "Scheduled")
        # a link preview cannot know its reader's zone either: the pad's own time, as on the share card (pad_when)
        desc = f"{f['veh']} launches {pl} for {pname} from {padfull}, {pad_when(when, f.get('tz'), at='')}. Status, the official webcast, and where to look from your ZIP code."
    else:
        status = RESULT.get(f.get("res"), "Flown")
        desc = f"{f['veh']} launched {pl} for {pname} from {padfull}, {pad_when(when, f.get('tz'), at='')}. Result: {status}. Replay and launch details."
    desc = desc.replace(" - ", " ")
    # the actions (Part B, simpler pages): one main button and the rest as quiet links. Before liftoff the main button is Set reminder (the
    # calendar file, the reminder that works on every device); from 15 minutes before liftoff, and in flight, it is Watch live (launch.js
    # swaps them as the time comes); after a flight, Watch the replay. The provider's other page, Share to Astro and Copy link are quiet
    opts = ctx["watch_opts"](f, ctx["providers"])
    live = kind == "up" and (f.get("st") == "flight" or ctx["is_live"](f, when, ctx["now"]))
    share = astro_link(f, when, ctx)
    prim, quiet = "", []
    cal = (f'href="launch.ics" download="{e(pid)}.ics"' if kind == "up" and f.get("st") != "flight" else "")
    if opts:
        a, b = opts
        if kind == "past":
            prim = f'<a class="btn pri" href="{e(a["url"])}" target="_blank" rel="noopener">Watch the replay<small>{e(a["src"])}</small></a>'
        elif live or not cal:
            prim = f'<a class="btn pri" data-watch href="{e(a["url"])}" target="_blank" rel="noopener">Watch live<small>{e(a["src"])}</small></a>'
        else:
            quiet.append(f'<a class="q" data-watch data-src="{e(a["src"])}" href="{e(a["url"])}" target="_blank" rel="noopener">Watch page</a>')
    elif kind == "past":
        quiet.append('<span class="none">No replay link yet.</span>')
    else:
        quiet.append('<span class="none">No official stream announced yet.</span>')
    if cal:
        if prim:
            quiet.insert(0, f'<a class="q" data-rem {cal}>Add to calendar</a>')
        else:
            prim = f'<a class="btn pri" data-rem {cal}>Set reminder<small>In your calendar</small></a>'
    if kind == "up" and f.get("st") != "flight":
        # launch alerts (alerts.py): follow this launch, its pad or its provider; nothing when alerts are off
        _pv = ctx["providers"].get(f.get("prov")) or {}
        _bl = _alerts.bell(launch=(pid, short_name(f.get("mis"), f.get("veh"))), pad=(f.get("site"), pad.get("n")), provider=(f.get("prov"), _pv.get("n")))
        if _bl:
            quiet.append(_bl)
    if kind == "up" and f.get("st") != "flight" and isinstance(pad.get("lat"), (int, float)) and isinstance(pad.get("lon"), (int, float)):
        # Launch night mode (night.js, loaded by lookup.js on this tap, or by itself in the half hour before liftoff for a ZIP that can see it)
        quiet.append('<button class="q" type="button" id="nmGo">Launch night mode</button>')
        quiet.append('<button class="q" type="button" id="wpGo">Make a wallpaper</button>')
    quiet.append(f'<a class="q" href="{e(share)}" target="_blank" rel="noopener">Share to Astro</a>')
    if kind == "up":
        quiet.append(f'<a class="q" href="{e(astro_link(f, when, ctx, room=True))}" target="_blank" rel="noopener">Talk about it on Astro</a>')
    quiet.append('<button class="q" type="button" id="copyLink" hidden>Copy link</button>')
    if kind == "up":
        quiet.append('<a class="q" href="webcal://astroradar.io/launches.ics">Subscribe to launches</a>')
    if ctx.get("share_id") == f.get("id"):
        quiet.append('<a class="q" href="share-square.jpg" download>Square card</a>')
    if not prim:  # no button at all (no stream, no replay, in flight): the line that says so takes the main place
        nn = next((q for q in quiet if 'class="none"' in q), "")
        if nn:
            quiet.remove(nn)
            prim = nn
    swap = f' data-live="{iso}"' if "data-rem" in prim and any("data-watch" in q for q in quiet) else ""
    acts = f'<div class="acts"{swap}>' + prim + "</div>\n"
    links = '<p class="alt">' + "".join(quiet) + "</p>\n"
    padn = pad.get("n") or ""
    loc = padfull[len(padn):].lstrip(", ") if padn and padfull.startswith(padn) else ""
    facts = [("Liftoff", f'<time datetime="{iso}" data-local="dt">{e(utc_txt)}</time>' + (f'<span class="nerd-only">{e(local_txt)} at the pad</span>' if local_txt else "")),
             ("Official name", "Payload not disclosed" if undisclosed(f.get("mis")) else e(f["mis"])),
             ("Status" if kind == "up" else "Result", e(status)),
             ("Vehicle", __import__("rocket_pages").vehicle_html(f["veh"])), ("Pad", e(padn or padfull))]
    if loc:
        facts.append(("Location", e(loc)))
    if f.get("orbit"):
        facts.append(("Orbit", e(f["orbit"])))
    if f.get("mt"):
        facts.append(("Mission type", e(f["mt"])))
    if prov.get("key"):
        facts.append(("Provider", f'<a href="/provider/{e(prov["key"])}/">{e(pname)}</a>'))
    elif prov.get("site"):
        facts.append(("Provider", f'<a href="{e(prov["site"])}" target="_blank" rel="noopener">{e(pname)}</a>'))
    elif pname:
        facts.append(("Provider", e(pname)))
    if kind == "up" and f.get("st") != "flight":
        # subscribe links: this pad's and this provider's calendars (calendar_feeds.py), which follow slips like launches.ics
        cal = []
        pkey = f.get("site") or pad.get("full") or ""
        if pkey in (ctx.get("padcal") or {}):
            cal.append(f'<a href="/calendar/pad/{e(ctx["padcal"][pkey])}.ics">This pad</a>')
        if prov.get("key"):
            cal.append(f'<a href="/calendar/provider/{e(prov["key"])}.ics">{e(pname)}</a>')
        cal.append('<a href="/launches.ics">Every launch</a>')
        facts.append(("Calendars", " · ".join(cal)))
    if opts and opts[1]:
        facts.append(("Live page", f'<a href="{e(opts[1]["url"])}" target="_blank" rel="noopener">{e(opts[1].get("name", pname))} live page</a> · {e(opts[1]["src"])}'))
    elif opts and kind == "up":
        facts.append(("Stream", f'<a href="{e(opts[0]["url"])}" target="_blank" rel="noopener">{e(opts[0]["src"])}</a>'))
    if safe(f.get("info")):
        facts.append(("Mission page", f'<a href="{e(f["info"])}" target="_blank" rel="noopener">Official mission page</a>'))
    sky = how = ""
    changes = (ctx.get("changes") or {}).get(pid) if ctx.get("changes") is not None else None
    if ctx.get("changes") is not None and changes is None:
        changes = []
    if kind == "up" and f.get("st") != "flight":
        got = sky_reach(f, when, ctx["ranges"])
        note, reach = got if got else (None, None)
        ctx["reach"] = reach
        # the Look Up card (lookup.js fills it from a typed ZIP or the home ZIP saved on the radar, radar.zipinfo, this browser only)
        sky = lookup_card(f, when, ctx, note)
        how = lookup_how(note)
    # the share card the build drew for this launch (share_image), else the site's own
    img = SITE + f"launch/{pid}/share.jpg" if ctx.get("share_id") == f.get("id") else SITE + "og-image.jpg"
    alt = (f"{title}, payload not disclosed, on Astro Radar" if undisclosed(f.get("mis")) else
           f"{short_name(f.get('mis'), f.get('veh'))}: {f.get('veh')} launch on Astro Radar")
    ld = ""
    if kind == "up" and f.get("st") != "flight":
        ev_status, moved = event_status(changes)
        ev = {"@context": "https://schema.org", "@type": "Event", "name": title, "description": desc, "startDate": iso, "url": url,
              "image": img, "eventStatus": ev_status,
              "eventAttendanceMode": "https://schema.org/MixedEventAttendanceMode" if opts else "https://schema.org/OfflineEventAttendanceMode"}
        place = {"@type": "Place", "name": pad.get("n") or padfull, "address": padfull}
        if isinstance(pad.get("lat"), (int, float)) and isinstance(pad.get("lon"), (int, float)):
            place["geo"] = {"@type": "GeoCoordinates", "latitude": pad["lat"], "longitude": pad["lon"]}
        ev["location"] = [place] + ([{"@type": "VirtualLocation", "url": opts[0]["url"]}] if opts else [])
        org = {"@type": "Organization", "name": pname}
        if prov.get("site"):
            org["url"] = prov["site"]
        ev["organizer"] = org
        if moved:
            ev["previousStartDate"] = moved
        ld ='<script type="application/ld+json">' + json.dumps(ev, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n"
    meta = "".join(f'<meta {k}="{n}" content="{e(v)}">\n' for k, n, v in (
        ("name", "description", desc), ("property", "og:type", "website"), ("property", "og:site_name", "Astro Radar"),
        ("property", "og:url", url), ("property", "og:title", title + " · Astro Radar"), ("property", "og:description", desc),
        ("property", "og:image", img), ("property", "og:image:width", "1200"), ("property", "og:image:height", "630"), ("property", "og:image:alt", alt),
        ("name", "twitter:card", "summary_large_image"), ("name", "twitter:title", title + " · Astro Radar"),
        ("name", "twitter:description", desc), ("name", "twitter:image", img), ("name", "twitter:image:alt", alt)))
    gen = ctx["generated"]
    short = short_name(f.get("mis"), f.get("veh"))
    official = '<p class="full nd">Payload not disclosed</p>\n' if undisclosed(f.get("mis")) else ""
    cd = ""
    if kind == "up":
        left = (when - ctx["now"]).total_seconds()
        cd = (f'<p class="cd" data-cd="{iso}" data-st="{e(f.get("st") or "")}" aria-live="off">'
              + e(cd_text(left, f.get("st"))) + "</p>\n")
    # a move later in the last hours before liftoff, from our change log (REVIEW-FABLE.md H2): the times on this page are the new ones
    late = late_by(f, changes)
    if late:
        flown = kind != "up" or f.get("st") == "flight" or when <= ctx["now"]
        cd += f'<p class="slip">{"Liftoff was" if flown else "The launch moved"} {e(dur_text(late))} {"late" if flown else "later"}.</p>\n'
    about = summary(f, kind, pname, tmark(when, utc_txt))
    status_cls = f"st-{e(f.get('st') or f.get('res') or '')}"
    mission = (__import__("flagship").section(f) + f"<p>{live_times(e(about))}</p>"
               + (f"<p lang=\"en\">{e(f['desc'])}</p><p class=\"src\">Mission description from Launch Library 2.</p>" if isinstance(f.get("desc"), str) and f["desc"].strip() else ""))
    details = ("<dl class=\"facts\">" + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts) + "</dl>\n"
               + how + (boom_note(f) if kind == "up" else "") + trust_strip(f, kind, ctx, changes) + change_log(changes, ctx) + area_map(f) + nasa_photo(f, e))
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<meta name=\"theme-color\" content=\"#04050C\">\n" + ctx["csp"].replace("connect-src 'self'", "connect-src 'self' https://api.weather.gov" + (" " + ctx["sightings"]["origin"] if ctx.get("sightings") else "")) +
            f"<title>{e(title)} · Astro Radar</title>\n{meta}<link rel=\"canonical\" href=\"{url}\">\n"
            +
            "<link rel=\"icon\" href=\"/favicon-32.png\" type=\"image/png\" sizes=\"32x32\">\n<link rel=\"apple-touch-icon\" href=\"/apple-touch-icon.png\">\n"
            + ctx["manifest"] +
            "<link rel=\"preload\" as=\"font\" type=\"font/woff2\" href=\"/fonts/barlow-condensed-600.woff2\" crossorigin>\n"
            # the body faces too: a face arriving after the first paint moved the page
            "<link rel=\"preload\" as=\"font\" type=\"font/woff2\" href=\"/fonts/barlow-400.woff2\" crossorigin>\n"
            "<link rel=\"preload\" as=\"font\" type=\"font/woff2\" href=\"/fonts/barlow-500.woff2\" crossorigin>\n"
            "<link rel=\"stylesheet\" href=\"/launch.css\">\n" + ld + "</head>\n<body class=\"lpage\">\n"
            + top_nav("launch") + f"<main id=\"main\" class=\"lp{' is-day' if kind == 'up' and 0 < (when - ctx['now']).total_seconds() <= 86400 else ''}\">\n"
            # Part B (simpler pages): the name and countdown, the Look Up verdict in one line, one main action; then Plan your trip and
            # the rest folded. The provider's logo and the status share one line
            # simple2: the first block is what a phone shows on its first screen (the name, the countdown, the one line view, the main
            # button); the provider and status, the rocket and pad, the quiet links and Look Up's reason follow (lp-meta)
            "<header class=\"lp-head\">" + crumb("/#launches", "All launches")
            + f"<div class=\"lp-key\"><h1>{e(short)}</h1>\n" + official + cd + sky + acts + "</div>\n"
            + "<div class=\"lp-meta\">"
            + f"<p class=\"kick\">{logo_chip(logo_of(f, ctx['providers'], ctx['others']), ctx['ratios'], 'card', brand=False)}"
            f"<span class=\"st\"><span class=\"dot {'up' if kind == 'up' else 'past'} {status_cls}\"></span>{e(status)}</span>{gov_badge(f)}</p>\n"
            + f"<p class=\"sub\">{e(f['veh'])} · {pad_link(pad, padn or padfull, ctx)}</p>\n"
            + ('<div id="luMore"></div>' if 'id="luData"' in sky else "") + links + "</div></header>\n"
            + (launch_day(f, when, ctx, changes) if kind == "up" else "") +
            "<div class=\"lp-body\">"
            + __import__("logbook_pages").saw_section(f, ctx, title_of(f["mis"], f["veh"]))
            + __import__("gowatch").trip(f, when, kind, ctx)
            + f"<details class=\"fold about\"><summary><h2>The mission</h2></summary>{mission}</details>\n"
            + f"<details class=\"fold more\"><summary><h2>Launch details</h2></summary>{details}</details>\n"
            + learn_line(f, kind) + pn_links(f, ctx) + __import__("cities").launch_line(f, kind, ctx) +
            f"<p class=\"upd\">{__import__('checked').inner('Launch Library 2', ctx.get('generated_html') or e(gen))} Times can change: <a href=\"/?launch={e(pid)}\">the radar</a> has the latest.</p>\n"
            "</div>\n</main>\n" + site_footer() +
            ("<script src=\"/model.js\" defer></script><script src=\"/lookup.js\" defer></script>\n" if sky and 'id="luData"' in sky else "") +
            "<script src=\"/launch.js\" defer></script>\n" + __import__("logbook_pages").SCRIPTS + "</body>\n</html>\n")


# Provider logos: data/providers.json gives a provider "logo" (a white SVG in assets/providers/, copied to dist/providers/) and "logoKind"
# ("word" when the logo spells the name, "mark" when it does not), or "mono" for a monogram badge; "others" does the same by Launch Library
# name for providers outside the list. Anything with neither gets a monogram from its name. logo_of and mono_of are ported to app.js
# (provLogo, monoOf): change them together.
MONO_SKIP = {"the", "of", "and", "co", "inc", "ltd", "llc", "corp", "corporation", "company", "group", "agency", "administration", "organisation",
             "organization", "space", "aerospace", "technology", "technologies", "science", "sciences"}


def mono_of(name):
    """Two or three letters for a provider with no logo: an acronym it starts with, else the initials of its main words."""
    words = [w for w in re.split(r"[^A-Za-z0-9]+", re.sub(r"\(.*?\)", " ", name or "")) if w]
    if not words:
        return "LP"
    if re.fullmatch(r"[A-Z0-9]{2,4}", words[0]):
        return words[0]
    keep = [w for w in words if w.lower() not in MONO_SKIP] or words
    if len(keep) == 1:
        caps = re.findall(r"[A-Z]", keep[0])
        return "".join(caps[:3]) if len(caps) > 1 else keep[0][:2].upper()
    return "".join(w[0] for w in keep[:3]).upper()


def _norm(n):
    return re.sub(r"[^a-z0-9]+", " ", (n or "").lower()).strip()


def logo_of(f, providers, others):
    """The provider of a launch as {n, logo, kind} or {n, mono}."""
    p = providers.get(f.get("prov"))
    if p:
        name, src = p["n"], p
    else:
        name = (f.get("pv") or {}).get("n") or "Launch provider"
        src = next((o for o in others if _norm(name) in [_norm(x) for x in o.get("names", [])]), {})
    if src.get("logo"):
        return {"n": name, "logo": src["logo"], "kind": src.get("logoKind", "mark"), "bc": src.get("brand", "")}
    return {"n": name, "mono": src.get("mono") or mono_of(name), "bc": src.get("brand", "")}


def svg_ratio(path):
    """Width over height from an SVG's viewBox."""
    m = re.search(r'viewBox="([-\d. ]+)"', path.read_text(encoding="utf-8"))
    v = [float(x) for x in m.group(1).split()]
    return round(v[2] / v[3], 3)


CHIP = {"row": (28, 112), "hero": (36, 210), "card": (30, 150)}


def chip_size(r, k):
    """Port of chipSize in app.js: the area rule at the slot's height, no wider than the slot, never under 10 px tall."""
    h, mw = CHIP[k]
    hh = min(h, (3.2 / r) ** .5 * h)
    w = hh * r
    if w > mw:
        hh = max(10, mw / r)
        w = hh * r
    return int(w + .5), int(hh + .5)


def logo_chip(g, ratios, k, base="/", brand=True):
    """Port of logoChip in app.js: the provider's logo on its chip (a mark or monogram with the short name beside it). brand=False leaves
    out the inline brand color (the launch pages' policy allows no inline style)."""
    bc = f' style="--bc:{e(g["bc"])}"' if brand and g.get("bc") else ""
    if g.get("logo"):
        w, hh = chip_size(ratios.get(g["logo"], 3), k)
        word = g["kind"] == "word"
        inner = f'<img class="plogo" src="{base}{e(g["logo"])}" width="{w}" height="{hh}" alt="{e(g["n"]) if word else ""}">' + ("" if word else f'<span class="lchip-n">{e(g["n"])}</span>')
        m = "" if word else " lchip-m"
    else:
        same = g["mono"].upper() == str(g["n"]).upper()  # a monogram that is the name already shows it once
        inner = f'<span class="pmono" aria-hidden="true">{e(g["mono"])}</span><span class="{"sr" if same else "lchip-n"}">{e(g["n"])}</span>'
        m = " lchip-m"
    return f'<span class="lchip lchip-{k}{m}"{bc}>{inner}</span>'


def safe(u):
    return isinstance(u, str) and re.fullmatch(r"https://[^\s\"'<>]+", u) is not None


CSS = """@font-face{font-family:'Barlow Condensed Fallback';src:local('Arial Narrow');font-weight:500;size-adjust:82.78%;ascent-override:120.8%;descent-override:24.16%;line-gap-override:0%;font-display:swap}
@font-face{font-family:'Barlow Condensed Fallback';src:local('Arial Narrow Bold'),local('ArialNarrow-Bold');font-weight:600;size-adjust:83.36%;ascent-override:119.96%;descent-override:23.99%;line-gap-override:0%;font-display:swap}
@font-face{font-family:'Barlow Fallback';src:local('Arial'),local('ArialMT');font-weight:400 500;size-adjust:91.4%;ascent-override:109.41%;descent-override:21.88%;line-gap-override:0%;font-display:swap}
@font-face{font-family:'Barlow Fallback';src:local('Arial Bold'),local('Arial-BoldMT');font-weight:600;size-adjust:88.6%;ascent-override:112.87%;descent-override:22.57%;line-gap-override:0%;font-display:swap}
@font-face{font-family:'Barlow';font-weight:400;font-display:swap;src:url(/fonts/barlow-400.woff2) format('woff2')}
@font-face{font-family:'Barlow';font-weight:600;font-display:swap;src:url(/fonts/barlow-600.woff2) format('woff2')}
@font-face{font-family:'Barlow Condensed';font-weight:600;font-display:swap;src:url(/fonts/barlow-condensed-600.woff2) format('woff2')}
:root{--bg:#04050C;--fg:#EEF0FF;--fg-2:#A3ABD1;--fg-3:#8089B5;--line:rgba(185,168,255,.16);--accent:#B9A8FF;--violet:#7C5CFF;--go:#45E0A0}
*{box-sizing:border-box}
html{background:var(--bg);color:var(--fg);font:400 16px/1.55 Barlow,'Barlow Fallback',system-ui,sans-serif;-webkit-text-size-adjust:100%}
body{margin:0;min-height:100vh;background:radial-gradient(1200px 600px at 70% -10%,rgba(124,92,255,.16),transparent 70%)}
a{color:var(--fg);text-decoration-color:var(--accent);text-underline-offset:3px}
a:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.top,main,footer{max-width:880px;margin:0 auto;padding:0 20px}
.top{display:flex;align-items:center;justify-content:space-between;min-height:76px}
.brand{display:flex;align-items:center;gap:10px;font-weight:600;font-size:13px;letter-spacing:.28em;text-transform:uppercase;text-decoration:none}
.all{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:var(--fg-2);text-decoration:none;padding:12px 0}
.all:hover{color:var(--fg)}
.kick{margin:28px 0 12px;font-size:12px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--fg-2);display:flex;align-items:center;gap:10px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--go)}.dot.past{background:var(--fg-3)}
.pv{display:flex;align-items:center;gap:12px;margin:36px 0 -8px;min-height:48px;font-size:12px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--fg-2)}
.fl{list-style:none;margin:0;padding:0;display:grid;gap:10px}.fl li{display:grid;gap:2px}.fl a{font-weight:600;color:#EEF0FF}.fl span{color:#C4CBE3}.fl time{color:#A7B0CE}
.place{margin:18px 0}.place h3{margin:0 0 6px;font-size:20px}.place p{margin:6px 0}.dist{color:#C4CBE3}.src{font-size:15px;color:#A7B0CE}.guide{display:grid;gap:8px;padding-left:20px}
.qr{margin:26px 0 0;display:grid;gap:8px;justify-items:start}.qr img{background:#fff;padding:10px;border-radius:10px}.qr figcaption{font-size:15px;color:#C4CBE3}
/* A1: a picture with width and height attributes never wider than its column; headings break evenly (no lone last word) */
figure.card img{max-width:100%;height:auto}h1,h2{text-wrap:balance}.btn{max-width:100%;box-sizing:border-box;overflow-wrap:anywhere}
.ph{margin:22px 0 0}.ph img{display:block;width:100%;height:auto;max-width:480px;border-radius:12px;background:#0B1228}.ph figcaption{margin-top:8px;font-size:14px;line-height:1.45;color:var(--fg2,#C4CBE3)}.gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:18px}.gal .ph{margin:0}.gal .ph img{max-width:100%}.ph a{color:#8DB4FF}
.plogo{display:block}
.lchip{display:inline-flex;align-items:center;gap:9px;min-height:48px;padding:8px 14px;border-radius:12px;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.14);text-transform:none;letter-spacing:.04em}
.lchip-n{font-size:14px;font-weight:600;color:var(--fg)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.pmono{display:inline-flex;align-items:center;justify-content:center;min-width:30px;height:30px;padding:0 6px;border-radius:8px;background:rgba(124,152,255,.12);color:#A8C2FF;font-size:11px;letter-spacing:.08em}
h1{margin:0;font:600 clamp(44px,9vw,92px)/.95 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;text-transform:uppercase;letter-spacing:.01em;overflow-wrap:anywhere}
.sub{margin:14px 0 0;color:var(--fg-2);letter-spacing:.06em}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:0;margin:34px 0 0;border-top:1px solid var(--line)}
.facts div{padding:16px 16px 16px 0;border-bottom:1px solid var(--line)}
dt{font-size:11px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--fg-3)}
dd{margin:6px 0 0;font:600 20px/1.3 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;letter-spacing:.02em}
dd span{display:block;font:400 14px/1.4 Barlow,system-ui,sans-serif;color:var(--fg-2);letter-spacing:0;margin-top:4px}
.acts{display:flex;flex-wrap:wrap;gap:12px;margin:30px 0 0}
.btn{display:inline-flex;flex-direction:column;justify-content:center;min-height:48px;padding:10px 20px;border:1px solid var(--line);font-size:13px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;text-decoration:none;color:var(--fg)}
.btn small{font-size:11px;font-weight:400;letter-spacing:.04em;text-transform:none;color:var(--fg-2)}
.btn.pri{background:#5E48D8;border-color:#5E48D8}.btn.pri small{color:#E4DEFF}
.btn:hover{border-color:var(--accent)}
.none{color:var(--fg-2);padding:12px 0}
.radar{margin:28px 0 0;color:var(--fg-2)}
.sky{margin:40px 0 0;padding:24px 0 0;border-top:1px solid var(--line)}
.sky h2{margin:0 0 12px;font:600 26px/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;text-transform:uppercase;letter-spacing:.04em}
.sky p{margin:0 0 12px;color:var(--fg-2);max-width:68ch}
.upd{margin:28px 0 0;font-size:13px;color:var(--fg-3)}
.full{margin:10px 0 0;font-size:17px;color:var(--fg)}.full.nd{color:var(--fg-2)}
.cd{margin:14px 0 0;min-height:1.4em;font:600 22px/1.4 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;letter-spacing:.04em;color:var(--fg);font-variant-numeric:tabular-nums}
.about{margin:30px 0 0}.about h2{margin:0 0 10px;font:600 26px/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;text-transform:uppercase;letter-spacing:.04em}
.about p{margin:0;color:var(--fg-2);max-width:68ch}.info p,.info li{max-width:68ch}.info h2{margin-top:30px}footer .pages span{color:var(--fg)}.about p+p{margin-top:12px}.about .src{font-size:13px;color:var(--fg-3)}
.zipv{color:var(--fg)!important}
footer{margin-top:56px;padding-bottom:40px;border-top:1px solid var(--line);font-size:13px;color:var(--fg-3)}
footer p{margin:16px 0 0}
@media (max-width:480px){.btn{flex:1 1 100%}.top{min-height:56px}.pv{margin:14px 0 -10px}.kick{margin:18px 0 8px}
h1{font-size:clamp(36px,11vw,48px)}.sub{margin-top:8px;font-size:15px}.full{font-size:16px;margin-top:6px}.cd{font-size:20px;margin-top:10px}
.acts{margin-top:16px;gap:10px}.acts .btn:not(.pri){flex:1 1 40%;padding:10px 12px}.facts{margin-top:24px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
/* the space look of the radar itself: deep navy, cool blue, soft glass blocks with no outline, the solid blue button (violet only in the mark) */
:root{--bg:#03050B;--fg-2:#A9B2D0;--fg-3:#8892B6;--line:rgba(150,175,255,.14);--accent:#8DB4FF;--cool:#8DB4FF;--btn:#3B66DA;--btn-2:#2A4FBF;--go:#3FD99A;--amber:#F2C15A;--live:#FF5468;
--glass:linear-gradient(180deg,rgba(124,152,255,.075),rgba(124,152,255,.022) 70%);--inner:inset 0 1px 0 rgba(196,214,255,.085),inset 0 0 36px rgba(92,132,255,.05);--r:14px}
:root{--bg-2:#060A18;--surface:rgba(6,10,24,.9);--surface-2:#0B1228;--line-c:#96AFFF;--star:#DCE6FF;--ac-next:#8DB4FF;--ac-launches:#FF9E7D;--ac-watch:#5FD6A4;--ac-space:#3FD0F0;--ac-academy:#F0C96B;--ac-astro:#B9A8FF;--ac-more:#9AA8CC}
body{background:radial-gradient(1100px 520px at 72% -12%,rgba(76,120,240,.13),transparent 70%),linear-gradient(180deg,var(--bg),#060A18 60%,var(--bg))}
a{text-decoration-color:rgba(141,180,255,.6)}a:hover{text-decoration-color:var(--cool)}a:focus-visible{outline-color:var(--cool)}
.top{position:sticky;top:0;z-index:5;background:rgba(3,5,11,.92);max-width:none;padding:0 max(20px,calc((100% - 840px)/2))}
.tnav{display:flex;align-items:center;gap:6px}.tnav a{display:inline-flex;align-items:center;min-height:44px;padding:0 10px;font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:var(--fg-2);text-decoration:none}
.tnav a:hover,.tnav a[aria-current]{color:var(--fg)}.tnav .n-astro{color:var(--cool)}.ul.prov li{align-items:center}.info h1+.pv{margin:18px 0 0}.info .pv+.sub{margin-top:14px}.ul.prov .lchip{min-height:40px;padding:6px 12px}
.btn{flex-direction:column;border:0;border-radius:12px;background:var(--glass),rgba(11,18,40,.72);box-shadow:var(--inner),inset 0 0 0 1px rgba(150,175,255,.12);transition:background .2s,box-shadow .2s}
.btn:hover{border-color:transparent;box-shadow:var(--inner),inset 0 0 0 1px rgba(141,180,255,.34)}
.btn.pri{background:linear-gradient(180deg,var(--btn),var(--btn-2));box-shadow:0 8px 24px rgba(59,102,218,.28),inset 0 1px 0 rgba(255,255,255,.18);color:#fff}.btn.pri small{color:#DCE6FF}
.facts{border:0;border-radius:var(--r);background:var(--glass),rgba(6,10,24,.6);box-shadow:var(--inner);padding:4px 20px}
.facts div{border-bottom:0;border-top:1px solid var(--line)}.facts div:nth-child(-n+4){border-top:0}
dt{color:var(--cool);opacity:.9}.lchip{border-radius:12px}
.sky,.astro-b{border-top:0;position:relative}.sky::before,.astro-b::before{content:"";position:absolute;left:0;right:0;top:0;height:1px;background:linear-gradient(90deg,rgba(150,175,255,0),rgba(150,175,255,.22) 22%,rgba(150,175,255,.22) 78%,rgba(150,175,255,0))}
footer{border-top:0;position:relative}footer::before{content:"";position:absolute;left:20px;right:20px;top:0;height:1px;background:linear-gradient(90deg,rgba(150,175,255,0),rgba(150,175,255,.2) 22%,rgba(150,175,255,.2) 78%,rgba(150,175,255,0))}
.card{margin:22px 0 0;padding:22px 22px 20px;border-radius:var(--r);background:var(--glass),rgba(6,10,24,.6);box-shadow:var(--inner)}
.card h2,.card h3{margin:0 0 8px}.card p{margin:0 0 10px;color:var(--fg-2)}.card .acts{margin-top:16px}
.astro-b{margin:40px 0 0;padding:24px 0 0}.astro-b h2{margin:0 0 12px;font:600 26px/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;text-transform:uppercase;letter-spacing:.04em}
.astro-b p{margin:0 0 12px;color:var(--fg-2);max-width:68ch}.muted{font-size:15px;color:var(--fg-3)}
.steps{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.steps li{display:grid;grid-template-columns:auto 1fr;gap:12px;align-items:start;padding:16px;border-radius:12px;background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner);color:var(--fg-2)}
.steps b{font:600 20px/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:#FFB57A}.steps strong{display:block;color:var(--fg);font-weight:600}
.ul{display:grid;gap:10px;list-style:none;margin:16px 0 0;padding:0}.ul li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 16px;padding:14px 16px;border-radius:12px;background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner)}
.ul .t{display:grid;gap:2px;min-width:0}.ul .t a{font-weight:600}.ul .t span{font-size:14px;color:var(--fg-3)}.ul .btn{min-height:44px;padding:8px 16px;font-size:12px}
.steps{grid-template-columns:repeat(2,minmax(0,1fr))}.ul time+span::before{content:" · "}.info h1{font-size:clamp(40px,7vw,68px)}.info>.sub{margin-bottom:24px}
@media (max-width:640px){.steps{grid-template-columns:minmax(0,1fr)}.muted,.ul .t span{font-size:16px}.ul.prov .lchip{display:none}.facts{padding:2px 16px}.facts div:nth-child(-n+4){border-top:1px solid var(--line)}.facts div:first-child{border-top:0}}
/* redesign (docs/REDESIGN.md): one type scale with the main page. Display headings (h1, h2) in Barlow Condensed capitals, everything
   else in sentence case: labels, buttons and the nav. Spacing on the 8 px grid; every list of launches is a row of glass */
:root{--t-xs:13px;--t-s:15px;--t-m:17px}
html{font-size:17px}
.brand{font-size:14px;min-height:44px}
.tnav{gap:2px}.tnav a{font-size:var(--t-s);font-weight:500;letter-spacing:.01em;text-transform:none;padding:0 12px}
.tnav a[aria-current]{color:var(--fg);box-shadow:inset 0 -2px 0 var(--cool)}
.gov{flex:none;font-size:var(--t-xs);font-weight:500;color:var(--fg-2);letter-spacing:.01em;white-space:nowrap}
.gov::before{content:"";display:inline-block;width:5px;height:5px;margin:0 7px 1px 0;border-radius:50%;background:var(--cool-2)}
.kick,.pv,dt,.btn,.all{letter-spacing:.01em;text-transform:none}
.kick,.pv{font-size:var(--t-s);font-weight:500}
dt{font-size:var(--t-xs);font-weight:600}
.btn{font-size:var(--t-s)}.btn small{font-size:var(--t-xs)}.ul .btn{font-size:var(--t-s)}
h1{font-size:clamp(40px,6vw,72px)}.info h1{font-size:clamp(40px,6vw,68px)}
h2,.sky h2,.about h2,.astro-b h2,.info h2{font:600 clamp(24px,2.6vw,30px)/1.15 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;text-transform:uppercase;letter-spacing:.02em;margin:40px 0 12px}
.card h2,.card h3{margin:0 0 8px}.card h2{font-size:24px}
h3{font:600 19px/1.3 Barlow,system-ui,sans-serif}
.sub{letter-spacing:0;font-size:var(--t-m)}
.cd{font-size:24px}
.fl{gap:10px;margin:16px 0 0}.fl li{padding:14px 16px;border-radius:12px;background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner);gap:4px}
.fl span,.fl time{font-size:var(--t-s)}
.place{padding:18px 20px;border-radius:var(--r);background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner)}
.place h3{font-size:20px}
.fnav{display:flex;flex-wrap:wrap;gap:0 4px;margin:20px 0 0}.fnav a{display:inline-flex;align-items:center;min-height:44px;padding:0 10px 0 0;margin-right:10px;color:var(--fg-2);text-decoration:none;font-size:var(--t-s)}
.fnav a:hover,.fnav a[aria-current]{color:var(--fg)}
footer{font-size:var(--t-s)}
.tnav a{white-space:nowrap}
@media (max-width:640px){.tnav a{padding:0 8px}h2,.sky h2,.about h2,.astro-b h2,.info h2{margin-top:32px}}
@media (max-width:520px){.brand{font-size:0;gap:0}}

.amap{margin:24px 0 0;max-width:440px}.amw{position:relative;aspect-ratio:1;border-radius:var(--r);overflow:hidden;background:#0B1228}.amw img{display:block;width:100%;height:100%}.amw svg{position:absolute;inset:0;display:block;width:100%;height:100%}
.amap figcaption{margin-top:8px;font-size:var(--t-s);color:var(--fg-2)}.amap figcaption b{color:var(--fg);font-weight:600}
.pn{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:40px 0 0}
.pn a{display:grid;gap:2px;padding:14px 18px;border-radius:12px;background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner);text-decoration:none;min-height:44px}
.pn a:hover{box-shadow:var(--inner),inset 0 0 0 1px rgba(141,180,255,.34)}
.pn span{font-size:var(--t-xs);color:var(--cool)}.pn b{font-weight:600;color:var(--fg)}.pn i{font-style:normal;font-size:var(--t-s);color:var(--fg-2)}
.pn .next{text-align:right}.pn .next:only-child{grid-column:1/-1}
/* Live from space and Space news (space_pages.py): one column of glass cards on a phone, two from 900 px; every card ends with its source
   and its time. News: three groups of headlines, each a plain row with the publisher and date */
.lvg{display:grid;gap:16px;margin:24px 0 0}@media (min-width:900px){.lvg{grid-template-columns:repeat(2,minmax(0,1fr));align-items:start}}
.lv{margin:0;padding:20px 22px;border-radius:var(--r);background:var(--glass),rgba(6,10,24,.6);box-shadow:var(--inner);min-width:0}
.lv h2{margin:0 0 10px}.lv p{margin:0 0 10px;color:var(--fg-2)}.lv p a{color:var(--fg)}
.lv .big{font:600 30px/1.1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg);margin-bottom:6px}
.lv-pic{margin:0 0 12px}.lv-pic img{display:block;width:100%;max-width:360px;height:auto;margin:0 auto;border-radius:50%;background:#000}
.iss p{color:var(--fg)}.iss-now{font-variant-numeric:tabular-nums;min-height:3.2em}.iss-pass{min-height:6.4em}@media (min-width:900px){.iss-pass{min-height:4.8em}}\n.nfresh{display:grid;justify-items:start;gap:8px;margin:16px 0 0}.nfresh .upd2{margin:0!important}.nfresh .btn{min-height:44px;padding:0 16px;visibility:hidden}.nfresh .btn.on{visibility:visible}
.scales{list-style:none;margin:6px 0 10px;padding:0;display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--fg)}.scales b{font-weight:500;color:var(--fg-2)}
.evl{list-style:none;margin:6px 0 10px;padding:0;display:grid;gap:2px}.evl li{display:grid;gap:0}.evl a{display:flex;align-items:center;min-height:44px;color:var(--fg);font-weight:600}.evl span{margin-top:-8px}.evl span{font-size:var(--t-s);color:var(--fg-3)}
.cred{font-size:var(--t-s)}.cred a{color:var(--cool)!important}
.upd2{font-size:var(--t-s);color:var(--fg-3)!important;margin:0!important}
.lv-src,.ns{margin:32px 0 0}
.nl{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:10px}
.nl li{display:grid;gap:4px;padding:14px 16px;border-radius:12px;background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner)}
.nl a{font-weight:600;color:var(--fg);text-decoration:none}.nl a:hover{text-decoration:underline}.news .ndw{display:block}.news .nl a.ndisc,.news .ntop a.ndisc{display:inline-flex;align-items:center;min-height:44px;font-size:var(--t-s);font-weight:500;color:var(--fg-2);text-decoration:underline}.nsrc{font-size:var(--t-s);color:var(--fg-3)}.nl p{margin:0;color:var(--fg-2)}
#newsUpd{margin-top:20px!important}
.nums ul{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
.nums li{display:grid;gap:2px;padding:16px 18px;border-radius:12px;background:var(--glass),rgba(6,10,24,.5);box-shadow:var(--inner)}
.nums b{font:600 34px/1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg);font-variant-numeric:tabular-nums}.nums span{color:var(--fg)}.nums i{font-style:normal;font-size:var(--t-s);color:var(--fg-3)}
@media (max-width:640px){.lv{padding:18px 16px}.evl span,.nsrc,.cred,.upd2,.nums i{font-size:16px}}
.tmore{position:relative}.tmore summary{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 10px;cursor:pointer;list-style:none;color:var(--fg-2);font-size:var(--t-s);font-weight:500}
.tmore summary::-webkit-details-marker{display:none}.tmore[open] summary,.tmore summary:hover{color:var(--fg)}
.tmore-p{position:absolute;right:0;top:100%;z-index:10;min-width:190px;display:grid;padding:6px;border-radius:12px;background:#0B1228;box-shadow:0 12px 32px rgba(0,0,0,.5),inset 0 0 0 1px rgba(150,175,255,.14)}
.tmore-p a{display:flex;align-items:center;min-height:44px;padding:0 12px;border-radius:8px;color:var(--fg-2);text-decoration:none;font-size:var(--t-s)}
.tmore-p a:hover,.tmore-p a[aria-current]{color:var(--fg);background:rgba(124,152,255,.08)}
.tmore-p .m-watch,.tmore-p .m-astro{display:none}
@media (max-width:640px){.tnav .n-watch,.tnav .n-astro{display:none}.tmore-p .m-watch,.tmore-p .m-astro{display:flex}}
@media (max-width:360px){.tnav a{padding:0 6px}}
/* ds: the Look Up design system (docs/LOOKUP.md section 2), last so it wins. One type scale (13, 16 or 17, 20, 28 and the display size),
   one spacing scale (4 to 96), one accent (the blue, for the action and links), one card (the surface, 16 px radius, no border), one
   width for the header, the page and the footer (1200). The design is mission control (docs/LOOKUP.md section 2): on a launch page
   (body.lpage) the page is black and the data comes first */
:root{--t-xs:13px;--t-s:16px;--t-m:17px;--t-l:20px;--t-xl:28px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;--card:rgba(10,16,36,.78);--rc:16px;--maxw:1240px}
.top,main,footer{max-width:var(--maxw);padding:0 max(24px,env(safe-area-inset-left,0px))}
@media (max-width:640px){.top,main,footer{padding:0 max(16px,env(safe-area-inset-left,0px))}}
html{font-size:var(--t-m)}body{line-height:1.55}
.kick,.sub,.full{font-size:var(--t-s)}.muted,.src,.upd,footer{font-size:var(--t-xs)}dd span{font-size:var(--t-xs)}
dt{font-size:var(--t-xs);font-weight:500;color:var(--fg-3);letter-spacing:0}
dd{font:500 var(--t-s)/1.4 Barlow,system-ui,sans-serif;letter-spacing:0}
h2,.sky h2,.about h2,.astro-b h2,.info h2{font-size:var(--t-xl);margin:var(--s7) 0 var(--s3)}
:focus-visible{outline:2px solid var(--cool);outline-offset:3px;border-radius:6px}
a,button,summary,input{scroll-margin:96px}
/* the launch page: the header across the page, then two columns on a desktop (the story, and an aside with Look up and the facts);
   one column on a phone with Look up straight after the header */
.lp-head{padding:var(--s5) 0 0;position:relative}
.lp-head h1{font-size:clamp(40px,5.6vw,80px);line-height:.95}
.lp-head .cd{font-size:var(--t-l);margin-top:var(--s3)}
.lp-head .acts{margin-top:var(--s5)}
.lp-cols{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s7);margin-top:var(--s7)}
.lp-side,.lp-main{min-width:0}
@media (min-width:1000px){.lp-cols{grid-template-columns:minmax(0,1fr) 400px;align-items:start}.lp-side{grid-column:2;grid-row:1;position:sticky;top:var(--s5)}.lp-main{grid-column:1;grid-row:1}
  .lp-main>:first-child h2,.lp-main>:first-child{margin-top:0}}
.lp-side{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s5)}
.lp-side h2{margin:0;font-size:var(--t-l)}
.lp .facts{margin:0;padding:var(--s2) var(--s5);border:0;border-radius:var(--rc);background:var(--card);box-shadow:none;grid-template-columns:minmax(0,1fr)}
.lp .facts div,.lp .facts div:nth-child(-n+4){padding:var(--s3) 0;border:0;border-top:1px solid var(--line);display:grid;grid-template-columns:120px minmax(0,1fr);gap:var(--s3);align-items:baseline}
.lp .facts div:first-child{border-top:0}
.lp .facts dd{margin:0}
/* the trust strip: four quiet lines under the actions */
.trust{list-style:none;margin:var(--s5) 0 0;padding:0;display:flex;flex-wrap:wrap;gap:var(--s2) var(--s6);font-size:var(--t-xs);color:var(--fg-3)}
.trust li{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px;min-height:24px}
.trust span{color:var(--fg-3)}.trust b,.trust a,.trust time{color:var(--fg);font-weight:500}.trust i{font-style:normal;color:var(--fg-3)}
.trust a{display:inline-flex;align-items:center;min-height:24px}
.conf::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:6px;background:var(--fg-3);vertical-align:1px}
.c-confirmed::before{background:var(--go)}.c-not::before,.c-estimated::before{background:var(--amber)}
/* cards: Look up, the sonic boom, the change log */
.lu,.boom{padding:var(--s5);border-radius:var(--rc);background:var(--card)}
@media (max-width:640px){.lu,.boom,.lp .facts{padding:var(--s4)}.lp .facts{padding:var(--s2) var(--s4)}.lp .facts div,.lp .facts div:nth-child(-n+4){grid-template-columns:104px minmax(0,1fr)}}
.lu-h{display:flex;align-items:center;justify-content:space-between;gap:var(--s3)}
.est{font-size:var(--t-xs);color:var(--fg-3)}
.lu-zip{margin:var(--s4) 0 0}.lu-zip label{display:block;font-size:var(--t-xs);color:var(--fg-3);margin-bottom:6px}
.lu-in{display:flex;gap:var(--s2)}
.lu-in input{flex:1 1 auto;min-width:0;min-height:48px;padding:0 var(--s4);border:0;border-radius:12px;background:rgba(150,175,255,.08);color:var(--fg);font:500 var(--t-l)/1 Barlow,system-ui,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:.06em;box-shadow:inset 0 0 0 1px rgba(150,175,255,.18)}
.lu-in input:focus-visible{outline:2px solid var(--cool);outline-offset:2px}
.lu-in .btn{flex:0 0 auto;min-height:48px}
.lu-out{margin-top:var(--s4)}.lu-out p{margin:0 0 var(--s2);color:var(--fg-2)}
.lu-v{font-size:var(--t-s);color:var(--fg)!important}.lu-v b{font:600 var(--t-xl)/1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;margin-right:4px}
.lu-yes b,.lu-likely b{color:var(--go)}.lu-maybe b{color:var(--amber)}.lu-unlikely b,.lu-below b{color:var(--fg-2)}
.lu-r{color:var(--fg)!important}
.fm{margin:var(--s3) 0 0}
.fmap{display:block;width:100%;max-width:520px;height:auto;color:var(--fg-2);border-radius:var(--r)}
.fmap .fm-v{stroke:var(--cool)}.fmap .fm-d{fill:var(--cool)}.fmap .fm-o{fill:var(--accent);stroke:var(--bg)}
.fm-key{display:flex;flex-wrap:wrap;gap:4px 16px;margin:6px 0 0;padding:0;list-style:none;font-size:var(--t-xs);color:var(--fg-3)}
.fm-note{margin:4px 0 0;font-size:var(--t-xs);color:var(--fg-3)}
.lu-f{list-style:none;margin:var(--s3) 0 0;padding:0;display:grid;gap:0}
.lu-f li{display:grid;grid-template-columns:88px minmax(0,1fr);gap:var(--s3);padding:10px 0;border-top:1px solid var(--line);font-size:var(--t-s)}
.lu-f span{color:var(--fg-3);font-size:var(--t-xs);padding-top:3px}.lu-f b{font-weight:500;color:var(--fg)}
.lu .src{margin:var(--s4) 0 0;color:var(--fg-3)}.lu .zipv{margin:var(--s3) 0 0;font-size:var(--t-xs);color:var(--fg-2)!important}
.boom p{margin:var(--s2) 0 0;color:var(--fg-2)}
.chg ol{list-style:none;margin:0;padding:0;display:grid}
.chg li{display:grid;grid-template-columns:200px minmax(0,1fr);gap:var(--s4);padding:var(--s3) 0;border-top:1px solid var(--line)}
.chg time{color:var(--fg-3);font-size:var(--t-xs);padding-top:2px}
@media (max-width:640px){.chg li{grid-template-columns:minmax(0,1fr);gap:2px}}
/* launch day: the status first, then the provider's timeline */
.lday{margin:var(--s6) 0 0;padding:var(--s5);border-radius:var(--rc);background:var(--card)}
.lday-k{margin:0;font-size:var(--t-xs);color:var(--fg-3)}
.lday-s{margin:4px 0 var(--s3);font:600 clamp(34px,4vw,48px)/1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;display:flex;align-items:center;gap:12px}
.lday-s i{width:12px;height:12px;border-radius:50%;background:var(--fg-3)}.s-go i{background:var(--go)}.s-hold i,.s-tbd i{background:var(--amber)}.s-scrub i{background:var(--live)}
.tl{list-style:none;margin:0;padding:0;display:grid;max-height:420px;overflow:auto}
.tl li{display:grid;grid-template-columns:96px minmax(0,1fr) auto;gap:var(--s3);padding:10px 0;border-top:1px solid var(--line);font-size:var(--t-s)}
.tl b{font-weight:600;color:var(--fg)}.tl time{color:var(--fg-3);font-size:var(--t-xs);padding-top:2px}
@media (max-width:640px){.tl li{grid-template-columns:84px minmax(0,1fr)}.tl time{display:none}}
/* mission control on a launch page: black, data forward, the countdown large */
body.lpage{background:#000}
.lpage .lp-head .cd{font:600 clamp(28px,3.4vw,44px)/1.1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:.01em}
.lpage .lu,.lpage .boom,.lpage .lp .facts,.lpage .lday{background:transparent;box-shadow:inset 0 0 0 1px var(--line)}
main{position:relative;z-index:0}
html{scroll-padding-top:88px}
/* Copy link keeps its place before launch.js shows it, so the trust strip and launch day block below it never move */
#copyLink[hidden]{display:inline-flex!important;visibility:hidden}
/* reading pages (Florida, providers, About, Privacy, Data sources): lists and text in one 880 px column, the header and footer at 1240 */
main:not(.lp)>.fl,main:not(.lp)>.ul,main:not(.lp)>.place,main:not(.lp) .places,main:not(.lp)>p,main:not(.lp)>ul,main:not(.lp)>ol{max-width:880px}
body{overflow-x:clip}
.top{max-width:none;padding:0 max(24px,calc((100% - 1192px)/2))}
@media (max-width:640px){.top{padding:0 16px}}
/* Part 0: wide screens and readable small text. From 1600 px the header, page and footer grow to 1520 (1600 from 2000), the launch page's aside
   to 440; paragraphs stay under about 75 characters; small text is 14 px on a desktop and 13 on a phone (the wordmark aside) */
@media (min-width:641px){:root{--t-xs:14px}}
.all,.kick,.pv,dt,.btn small,.upd,.about .src,footer,.tnav a,.ul .btn,.btn{font-size:max(var(--t-xs),13px)}
.lpage .btn{font-size:var(--t-s)}
@media (min-width:1600px){:root{--maxw:1520px}.top{padding:0 max(24px,calc((100% - 1472px)/2))}.lp-cols{grid-template-columns:minmax(0,1fr) 440px}}
@media (min-width:2000px){:root{--maxw:1600px}.top{padding:0 max(24px,calc((100% - 1552px)/2))}}
main p,main li>span,.lu-out p,main:not(.lp) p,main:not(.lp)>p{max-width:68ch}
html:not(.nerd) .nerd-only{display:none!important}
/* Remember it (Part 3): I saw it on a launch page and Your launches. Chips for what you saw, badges as quiet cards, no counters to chase */
.saw{margin:0 0 var(--s6);padding:var(--s5);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
.saw h2{margin:0 0 var(--s2)}.saw-s,.saw-h{color:var(--fg-2)}.saw-h{font-size:var(--t-xs);margin:4px 0 var(--s3)}
.saw form label,.saw legend{display:block;font-weight:600;margin:var(--s3) 0 6px}
.saw input[type=text],.saw input:not([type]),.saw textarea{width:100%;min-height:48px;padding:10px 14px;border:0;border-radius:12px;background:rgba(150,175,255,.08);color:var(--fg);font:500 var(--t-s)/1.4 Barlow,system-ui,sans-serif;box-shadow:inset 0 0 0 1px rgba(150,175,255,.18)}
.saw fieldset{border:0;margin:0;padding:0}.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{display:inline-flex!important;align-items:center;gap:8px;min-height:44px;margin:0!important;padding:0 14px;border-radius:999px;background:rgba(150,175,255,.08);box-shadow:inset 0 0 0 1px rgba(150,175,255,.18);font-weight:500!important;cursor:pointer}
.chip input{width:18px;height:18px;accent-color:var(--cool)}
.saw .acts{margin-top:var(--s4)}.saw-msg{min-height:1.5em;margin:var(--s2) 0 0;color:var(--fg-2)}
.lb-top{display:flex;flex-wrap:wrap;align-items:baseline;gap:var(--s4);margin:var(--s5) 0}
.lb-big{margin:0;font:600 clamp(40px,6vw,72px)/1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg)}
.lb-note{color:var(--fg-2);font-size:var(--t-xs)}
.bdgs{list-style:none;margin:var(--s3) 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(220px,100%),1fr));gap:var(--s3)}
.bdg{position:relative;display:grid;gap:2px;padding:var(--s4);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
.bdg b{font:600 var(--t-l)/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg)}.bdg span{color:var(--fg-2);font-size:var(--t-xs)}
.bdg i{position:absolute;top:12px;right:14px;font-style:normal;font-size:var(--t-xs);color:var(--cool)}
.bdg-special{box-shadow:inset 0 0 0 1px rgba(150,175,255,.32)}
.lb-list{list-style:none;margin:var(--s3) 0;padding:0;display:grid;gap:var(--s3)}
.lb-e{padding:var(--s4) var(--s5);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
.lb-e p{margin:0 0 4px}.lb-t a{font-weight:600;color:var(--fg)}.lb-m,.lb-n{color:var(--fg-2)}.lb-e .lnk{display:inline-flex;align-items:center;min-height:44px;color:var(--cool);background:none;border:0;padding:0;font:inherit;cursor:pointer}
.lb-card{display:block;width:min(360px,100%);height:auto;margin:var(--s4) 0;border-radius:var(--rc);box-shadow:inset 0 0 0 1px var(--line)}
#lbYear{min-height:48px;padding:0 12px;border-radius:12px;background:rgba(150,175,255,.08);color:var(--fg);border:0;font:600 var(--t-s) Barlow,system-ui,sans-serif;box-shadow:inset 0 0 0 1px rgba(150,175,255,.18)}
label.btn{cursor:pointer}
.saw [hidden],#logbook [hidden]{display:none!important}

/* Go watch (Part 2): Plan your trip on a launch page, the guides and the pad pages. Three key facts, then the places nearest first; each
   place's distance, map link, parking and fees, the rest behind a details */
.trip{margin:var(--s7) 0 0}.trip h3{margin:var(--s5) 0 var(--s2);font-size:var(--t-l)}
.trip-lede{color:var(--fg-2)}
.lb{margin:var(--s3) 0;display:grid;gap:var(--s2)}.lb label{font-size:var(--t-s);color:var(--fg)}.lb input{width:8em;min-height:44px;padding:0 var(--s3);border-radius:var(--rc);border:0;background:var(--surface-2);color:var(--fg);font:inherit;box-shadow:inset 0 0 0 1px var(--line)}
.chk{list-style:none;margin:0 0 var(--s4);padding:0}.chk li{position:relative;padding:var(--s2) 0 var(--s2) 28px}.chk li::before{content:"";position:absolute;left:0;top:calc(var(--s2) + 4px);width:16px;height:16px;border-radius:3px;box-shadow:inset 0 0 0 1.5px var(--fg-2)}
.gd{display:grid;gap:var(--s2);margin:var(--s3) 0}.gd input{width:8em;min-height:44px;padding:0 var(--s3);border-radius:var(--rc);border:0;background:var(--surface-2);color:var(--fg);font:inherit;box-shadow:inset 0 0 0 1px var(--line)}.gd .lb-out{margin:0;font:600 var(--t-l)/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif}.gd .lb-out:empty{display:none}
.lb-btn{justify-self:start;min-height:44px;padding:0 var(--s4);border-radius:var(--rc);border:0;background:var(--surface-2);color:var(--fg);font:inherit;cursor:pointer;box-shadow:inset 0 0 0 1px var(--line)}
.lb .lb-out{margin:0;font:600 var(--t-l)/1.1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg)}.lb .lb-out:empty{display:none}.lb .lb-note,.trip .lb-scrub{margin:0;font-size:var(--t-xs);color:var(--fg-2);max-width:68ch}
.trip-key{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s3);margin:var(--s4) 0}
@media (min-width:700px){.trip-key{grid-template-columns:repeat(3,minmax(0,1fr))}}
.trip-key>div{display:grid;gap:2px;padding:var(--s4);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
.trip-key span{font-size:var(--t-xs);color:var(--fg-2)}.trip-key b{font:600 var(--t-xl)/1.1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg)}
.trip-key i{font-style:normal;font-size:var(--t-xs);color:var(--fg-2)}
.vfig{margin:var(--s4) 0}.vmap{display:block;width:100%;max-width:520px;height:auto}.vbg{fill:var(--card)}.vpad{fill:var(--amber)}.vdot{fill:var(--cool)}
.vn{fill:var(--bg);font:600 15px Barlow,sans-serif}.vl{fill:var(--fg);font:500 15px Barlow,sans-serif}.vfig figcaption{margin-top:8px;font-size:14px;color:var(--fg-2)}
.vtips{margin:var(--s3) 0 0;padding-left:20px}.vtips li{margin:0 0 var(--s3)}.vsrc{display:block;font-size:14px;color:var(--fg-2)}
.spots{list-style:none;margin:var(--s4) 0 0;padding:0;display:grid;gap:var(--s3)}
@media (min-width:1100px){main:not(.lp) .spots{grid-template-columns:repeat(2,minmax(0,1fr))}}
.spot{padding:var(--s4) var(--s5);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line);min-width:0}
.spot h3{margin:0 0 6px;font-size:var(--t-l)}.spot p{margin:0 0 6px;max-width:68ch}
.sp-d{color:var(--fg)}.sp-d a{color:var(--cool);display:inline-flex;min-height:44px;align-items:center}
.sp-o{font-size:var(--t-xs);color:var(--fg-2)}
.sp-k span{display:inline-block;min-width:64px;font-size:var(--t-xs);color:var(--fg-2)}
.sp-more summary{display:inline-flex;align-items:center;min-height:44px;cursor:pointer;color:var(--fg);font-weight:600}
.sp-more dl{display:grid;gap:8px;margin:var(--s2) 0}.sp-more dl div{display:grid;gap:2px}.sp-more dd{margin:0;color:var(--fg-2)}
.sp-src{margin:var(--s2) 0 0;padding-left:18px;font-size:var(--t-xs);color:var(--fg-2)}.sp-src a{color:var(--cool)}
.big{font:600 clamp(24px,3vw,34px)/1.2 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg)}

/* Live from space (Part 1): a calm dashboard. One hero card (today's Earth from EPIC, large), then a grid where every card is one big
   visual or number, one short line, More, and its source and time at the foot. Four cards fill the grid with no holes at every width: one
   column on a phone, two from 768 (the ISS and Earth events across both), three from 1280 (ISS and Earth events take two). Cards in a row
   are the same height and their feet line up. Text at least 14 px (13 on a phone), the source line at 14 and AA on the card */
.lv-hero{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s5);margin:var(--s6) 0 0;padding:var(--s5);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
.lv-disk{margin:0 auto;width:100%;max-width:560px;aspect-ratio:1;border-radius:50%;overflow:hidden;background:#000}
.lv-disk img{display:block;width:100%;height:100%;object-fit:cover;transform:scale(1.035)}.lv-disk img.raw{transform:scale(1.19)}
.lv-ht{display:flex;flex-direction:column;gap:var(--s3);min-width:0}
.lv-hero h2,.lvc h2{margin:0;font:600 var(--t-xs)/1.3 Barlow,system-ui,sans-serif;letter-spacing:.02em;text-transform:none;color:var(--fg-2)}
.lvc-big{margin:0;font:600 clamp(28px,3vw,40px)/1.1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg);font-variant-numeric:tabular-nums}
.lv-hero .lvc-big{font-size:clamp(30px,3.6vw,48px)}
.lvc-sub{display:block;margin-top:4px;font:500 var(--t-s)/1.3 Barlow,system-ui,sans-serif;color:var(--fg-2)}.lvc-sub b{color:var(--fg)}
.lvc-line{margin:0;font-size:var(--t-s);color:var(--fg);max-width:60ch}
.lvc-line a,.lvc-mi a{color:var(--cool)}
@media (min-width:900px){.lv-hero{grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center;padding:var(--s6)}.lv-ht{gap:var(--s4)}}
@media (min-width:1280px){.lv-hero{grid-template-columns:minmax(0,560px) minmax(0,1fr);gap:var(--s7)}}
.lvgrid{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--s4);margin:var(--s4) 0 0}
@media (min-width:768px){.lvgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.lvg4 .lv-iss,.lvg4 .lv-ev{grid-column:span 2}
  .lvgrid:not(.lvg4)>.lvc:last-child:nth-child(odd){grid-column:span 2}}
@media (min-width:1280px){.lvgrid:not(.lvg4)>.lvc:last-child:nth-child(odd){grid-column:auto}}
@media (min-width:1280px){.lvgrid{grid-template-columns:repeat(3,minmax(0,1fr))}.lvgrid:not(.lvg4){grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}}
.lvgrid.lvg2{grid-template-columns:minmax(0,1fr)}
@media (min-width:768px){.lvgrid.lvg2{grid-template-columns:repeat(2,minmax(0,1fr))}}
.mn-d{display:block;width:96px;height:96px;margin:4px 0 8px}.mn-b{fill:var(--surface-2)}.mn-l{fill:var(--star)}
#mnRise{min-height:44px}#mnRise a{display:inline-flex;align-items:center;min-height:44px}
.lvc{display:flex;flex-direction:column;gap:var(--s3);margin:0;padding:var(--s5);border-radius:var(--rc);background:var(--card);box-shadow:inset 0 0 0 1px var(--line);min-width:0}
.lvc-f,.lv-ht .lvc-f{margin-top:auto;padding-top:var(--s3);border-top:1px solid var(--line);display:flex;flex-direction:column;gap:2px;font-size:var(--t-xs);color:var(--fg-2)}
.lvc-f .upd2{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lvc-mi a{display:inline-flex;align-items:center;min-height:44px}
.lv-ht .lvc-f{margin-top:var(--s2)}
.lvc-f .cred,.lvc-f .upd2{font-size:var(--t-xs)!important;color:var(--fg-2)!important}.lvc-f .upd2.stale{color:var(--amber)!important}
.lvc-f a{color:var(--cool);display:inline-flex;align-items:center;min-height:24px}
.lvc-more{margin:0}.lvc-more summary{display:inline-flex;align-items:center;gap:6px;min-height:44px;cursor:pointer;color:var(--fg);font-weight:600;font-size:var(--t-s);list-style:none}
.lvc-more summary::-webkit-details-marker{display:none}
.lvc-more summary::after{content:"";width:8px;height:8px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:translateY(-2px) rotate(45deg)}
.lvc-more[open] summary::after{transform:translateY(2px) rotate(225deg)}
.lvc-mi{display:grid;gap:var(--s3);padding-bottom:var(--s2)}.lvc-mi p{margin:0;color:var(--fg-2);font-size:var(--t-s)}
.lvc-mi ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}.lvc-mi li{display:grid;gap:2px;font-size:var(--t-s)}.lvc-mi li span{color:var(--fg-2);font-size:var(--t-xs)}
/* the ISS map: the world (NASA Blue Marble), the night side, the path for the next hour and the station */
.iss-map{position:relative;border-radius:12px;overflow:hidden;background:#000;aspect-ratio:960/360}
.iss-map img,.iss-map svg{position:absolute;inset:0;width:100%;height:100%;display:block}
.iss-night{fill:rgba(0,0,0,.55)}
.iss-trk{fill:none;stroke:var(--cool);stroke-width:2;stroke-dasharray:6 6;opacity:.9;vector-effect:non-scaling-stroke}
.iss-dot circle{fill:#fff}.iss-dot .iss-ring{fill:none;stroke:#fff;stroke-width:2;opacity:.55;vector-effect:non-scaling-stroke}
/* the Kp dial */
.kp{max-width:280px;width:100%;margin:0 auto}.kp svg{display:block;width:100%;height:auto}
.kp path{fill:none;stroke-width:14;stroke-linecap:butt}.kp-calm{stroke:var(--go)}.kp-uns{stroke:var(--amber)}.kp-storm{stroke:var(--live)}
.kp .kp-n{stroke:#fff;stroke-width:3.5;stroke-linecap:round}.kp-hub{fill:#fff}
.kp-t text{fill:var(--fg-2);font:600 14px Barlow,system-ui,sans-serif;text-anchor:middle}
/* the asteroids' distances in Moon distances */
.neo-ch svg{display:block;width:100%;height:auto}
.neo-ch .nl{stroke:var(--line);stroke-width:2}.neo-ch .ne{fill:var(--cool)}.neo-ch .nm{fill:none;stroke:#fff;stroke-width:2}
.neo-ch .nd{fill:var(--fg-2)}.neo-ch .nd-1{fill:var(--amber)}
.neo-ch text{fill:var(--fg-2);font:500 15px Barlow,system-ui,sans-serif;text-anchor:middle}
@media (max-width:600px){.neo-ch text{font-size:18px}}.neo-ax{margin:4px 0 0;font-size:var(--t-xs);color:var(--fg-2)}.neo-ch .nt path{stroke:var(--fg-3);stroke-width:1.5}
.neo-ch .nml{fill:var(--fg)}
/* Earth events by kind */
.evbars{list-style:none;margin:0;padding:0;display:grid;gap:8px;max-width:640px}
.evbars li{display:grid;grid-template-columns:minmax(120px,190px) minmax(0,1fr) 36px;gap:12px;align-items:center;font-size:var(--t-s)}
.evbars span{color:var(--fg-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.evbars b{text-align:right;font-variant-numeric:tabular-nums}
.evbars svg{display:block;width:100%;height:8px}.evbars rect{fill:var(--cool)}
@media (max-width:640px){.lv-hero,.lvc{padding:var(--s4)}.evbars li{grid-template-columns:minmax(0,1fr) 72px 30px}}

.nerd-utc{color:var(--fg-3)}
"""


# Copy link, and every time in the visitor's own zone (the page reads fine without it, in UTC)
JS = """(function(){var b=document.getElementById('copyLink');if(!b)return;var sh=!!navigator.share&&matchMedia('(pointer:coarse)').matches;b.hidden=false;b.textContent=sh?'Share link':'Copy link';
b.addEventListener('click',function(){var u=location.origin+location.pathname;if(sh){navigator.share({title:document.title,url:u}).catch(function(){});return}
var done=function(){b.textContent='Link copied';setTimeout(function(){b.textContent='Copy link'},2000)};if(navigator.clipboard)navigator.clipboard.writeText(u).then(done,function(){prompt('Copy this link',u)});else prompt('Copy this link',u)})})();
(function(){try{var nerd=false;try{nerd=!!JSON.parse(localStorage.getItem('radar.nerd')||'false')}catch(e){}if(nerd)document.documentElement.classList.add('nerd');
var t=document.querySelectorAll('time[data-local]'),F=function(o){return new Intl.DateTimeFormat('en-US',o)},fd=F({weekday:'short',month:'short',day:'numeric'}),fm=F({month:'short',day:'numeric'}),ft=F({hour:'numeric',minute:'2-digit',timeZoneName:'short'}),p2=function(n){return (n<10?'0':'')+n};
for(var i=0;i<t.length;i++){var d=new Date(t[i].getAttribute('datetime'));if(isNaN(d))continue;var m=t[i].getAttribute('data-local')||'dt';
t[i].textContent=m==='t'?ft.format(d):m==='d'?fm.format(d)+', '+ft.format(d):fd.format(d)+' · '+ft.format(d);
if(nerd&&m!=='t'){var u=document.createElement('span');u.className='nerd-utc';u.textContent=' · '+p2(d.getUTCHours())+':'+p2(d.getUTCMinutes())+' UTC';t[i].parentNode.insertBefore(u,t[i].nextSibling)}}}catch(e){}})();
"""

NOT_FOUND = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Page not found · Astro Radar</title>
<link rel="stylesheet" href="/launch.css">
<script src="/launch.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a><header class="top"><a class="brand" href="/"><img src="/mark.svg" width="28" height="28" alt="">Astro Radar</a></header>
<main id="main">
<h1>Not here</h1>
<p class="sub" id="nf">That page is not on Astro Radar. A launch page is kept only while the launch is in the feed (the next 30 days and the last 7).</p>
<div class="acts"><a class="btn pri" id="nfGo" href="/">Go to Astro Radar</a></div>
</main>
</body>
</html>
"""
# The countdown (each second within a day, each minute before); the line from the home ZIP is Look Up's own (lookup.js)
JS += """(function(){var c=document.querySelector('[data-cd]');function two(n){return(n<10?'0':'')+n}
function tick(){var t=Date.parse(c.getAttribute('data-cd')),s=Math.round((t-Date.now())/1000),st=c.getAttribute('data-st'),x;
if(isNaN(t))return;if(s>0){var d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);
x='Liftoff in '+(d?d+(d>1?' days ':' day ')+h+' h':h?h+' h '+two(m)+' min':m+' min '+two(s%60)+' s')+(st==='tbd'?', time to be confirmed':'')}
else{var a=Math.round(-s/60);x=a<1?'Liftoff now':a<90?'Launched '+a+(a>1?' minutes':' minute')+' ago':'Liftoff was '+Math.round(a/60)+' hours ago'}
if(c.textContent!==x)c.textContent=x;setTimeout(tick,s>0&&s<86400?1000-Date.now()%1000:30000)}if(c)tick()})();
"""
# Part B, simpler pages (the last block of launch.css, so it wins): space and hairlines instead of boxes, one main button and quiet links,
# the rest folded behind a plain summary line. Launch pages first (body.lpage)
SIMPLE_CSS = """
/* Phase 11 M10: the launch page's Look Up verdict is its hero: the verdict word in the Next accent (colour only, so the first screen does not move) */
.lpage .lu-v b{color:var(--ac-next)}.lpage .lu-v.lu-none b{color:var(--fg)}

/* Phase 11 M9: Astro (--ac-astro) and the pages of More (--ac-more): the accent on the title */
.as h1{color:var(--ac-astro)}.mo h1{color:var(--ac-more)}

/* Phase 11 M8: Space now pages (Live, News, Missions, Sky events), their own accent (--ac-space) */
/* Phase 12 M3: Missions and Sky events as dashboard cards, two columns from 900 px */
.sp .msnl,.sp .sevl{list-style:none;margin:var(--s4,16px) 0 0;padding:0;display:grid;grid-template-columns:1fr;gap:12px}
@media (min-width:900px){.sp .msnl,.sp .sevl{grid-template-columns:repeat(2,minmax(0,1fr))}}
.sp .msn,.sp .sev{padding:16px 18px;border-radius:var(--rc,16px);background:var(--card);box-shadow:inset 0 1px 0 rgba(255,255,255,.05);border:0;min-width:0}
.sp .msn h2,.sp .msn h3,.sp .sev h2,.sp .sev h3{margin-top:0;color:var(--ac-space)}
.sp .sw2{display:grid;grid-template-columns:repeat(4,auto);width:100%;max-width:560px;gap:4px;padding:4px;background:var(--surface-2,#0B1228);box-shadow:inset 0 0 0 1px var(--line)}
.sp .sw2 a{justify-content:center;padding:0 8px;font-size:var(--t-s,16px);white-space:nowrap}
.sp .sw2 a[aria-current]{background:var(--ac-space);color:var(--bg,#03050B);font-weight:600}
@media (max-width:480px){.sp .sw2 a{font-size:var(--t-xs,13px);padding:0 4px}}
.sp h1{color:var(--ac-space)}
.sp .crumb a{color:var(--ac-space)}

/* Phase 11 M7: Go watch pages, their own accent (--ac-watch) */
.gw{position:relative}
.gw h1{color:var(--ac-watch)}
.gw .crumb a,.gw .q{color:var(--ac-watch)}

/* Phase 12 M2: Go watch places as cards (name, distance, sound delay, Map, Parking and fees folded), two columns from 700 px */
main.info.gw .spots{display:grid;grid-template-columns:1fr;gap:12px}
@media (min-width:700px){main.info.gw .spots{grid-template-columns:repeat(2,minmax(0,1fr))}}
main.info.gw .spot{padding:16px 18px!important;border-radius:var(--rc,16px)!important;background:var(--card)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.05)!important;border-top:0!important}
main.info.gw .spot h3{font-size:var(--t-m);margin:0 0 4px;color:var(--ac-watch)}
main.info.gw .spot .sp-d{margin:0 0 8px}main.info.gw .spot .sp-d b{color:var(--fg)}
main.info.gw .spot .sp-more>summary{min-height:44px;display:flex;align-items:center;cursor:pointer;color:var(--fg-2)}
.wp-box{display:flex;flex-wrap:wrap;gap:20px;margin:8px 0}.wp-fig{margin:0;max-width:220px}.wp-fig figcaption{font-size:var(--t-xs);color:var(--fg-2)}.wp-c{display:block;width:100%;height:auto;border-radius:12px}.wp-acts{display:flex;gap:16px}
.q{display:inline-flex;align-items:center;min-height:44px;padding:0;border:0;background:none;color:var(--cool);font:500 var(--t-s)/1.3 Barlow,'Barlow Fallback',system-ui,sans-serif;text-decoration:none;cursor:pointer;letter-spacing:0;text-transform:none}
.q:hover{text-decoration:underline}.q span{color:var(--fg-2);font-weight:400}
.fold{margin:0;border-top:1px solid var(--line)}
.fold:last-of-type{border-bottom:1px solid var(--line)}
.fold>summary{display:flex;align-items:center;justify-content:space-between;gap:var(--s3);min-height:60px;cursor:pointer;list-style:none}
.fold>summary::-webkit-details-marker{display:none}
.fold>summary h2,.fold>summary h3{margin:0;font-size:var(--t-l)}
.fold>summary::after{content:"";flex:none;width:9px;height:9px;margin-right:6px;border-right:2px solid var(--fg-2);border-bottom:2px solid var(--fg-2);transform:translateY(-3px) rotate(45deg)}
.fold[open]>summary::after{transform:translateY(2px) rotate(-135deg)}
.fold>summary:hover h2,.fold>summary:hover h3{color:var(--cool)}
.fold[open]{padding-bottom:var(--s5)}
.lu-det>summary,.lu-how>summary,.sp-more>summary{display:inline-flex;align-items:center;min-height:44px;cursor:pointer;color:var(--cool);font-size:var(--t-s);font-weight:500}
.lpage .lp-head,.lpage .lp-body{max-width:760px}
.lpage .lp-head .kick{display:flex;align-items:center;flex-wrap:wrap;gap:var(--s3);margin:var(--s4) 0 var(--s3);font-size:var(--t-s);color:var(--fg-2)}
.lpage .kick .lchip{min-height:40px;padding:6px 12px}
.lpage .kick .st{display:inline-flex;align-items:center;gap:8px}
.lpage .lu{margin:var(--s5) 0 0;padding:0;border-radius:0;background:none;box-shadow:none}
.lpage .lu-zip{margin:0}.lpage .lu-zip label{display:block;margin:0 0 var(--s2);font-size:var(--t-s);color:var(--fg)}
.lpage .lu-in{max-width:400px}
.lpage .lu-out{margin:0}.lpage .lu-out:empty{display:none}
.lpage .lu-v{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;margin:0;font-size:var(--t-m);color:var(--fg)}
.lpage .lu-v b{font-size:var(--t-xl)}
.lpage .lu-ch{margin-left:4px;font-size:var(--t-s)}
.lpage .lu-r{margin:var(--s2) 0 0;max-width:62ch;color:var(--fg-2);font-size:var(--t-s)}
.lpage .lu-det ul{margin:var(--s2) 0 0}
.lpage .lu-how{margin:var(--s2) 0 0}.lpage .lu-how p{margin:var(--s2) 0 0;max-width:62ch;color:var(--fg-2);font-size:var(--t-s)}
.lpage .lp-head .acts{display:flex;flex-direction:column;align-items:flex-start;gap:var(--s2);margin:var(--s5) 0 0}
.lpage .lp-head .acts .btn.pri{min-width:min(260px,100%)}
.lpage .saw{padding:0 0 var(--s5);border-radius:0;background:none;box-shadow:none;border-bottom:1px solid var(--line)}
.lpage .saw .btn.pri{background:none;box-shadow:inset 0 0 0 1px var(--cool);color:var(--fg)}
.lpage .pn{margin-top:0}.lpage .pn a:first-child{border-top:0}
.lpage .alt{display:flex;flex-wrap:wrap;align-items:center;gap:0 var(--s5);margin:0}
.lpage .alt .none{padding:0;font-size:var(--t-s);color:var(--fg-2)}
.lpage .lp-body{margin-top:var(--s7)}
.lpage .lp-body>.trip{margin:0 0 var(--s6)}
.lpage .trip h2{margin:0 0 var(--s4)}
.lpage .trip-key{gap:0;margin:0}
.lpage .trip-key>div{padding:var(--s3) 0;border-radius:0;background:none;box-shadow:none;border-top:1px solid var(--line)}
@media (min-width:700px){.lpage .trip-key>div{padding:0 var(--s4);border-top:0;border-left:1px solid var(--line)}.lpage .trip-key>div:first-child{padding-left:0;border-left:0}}
.lpage .spots{gap:0;margin:var(--s5) 0 0}
.lpage .sp-c{padding:var(--s3) 0;border-radius:0;background:none;box-shadow:none;border-top:1px solid var(--line)}
.lpage .sp-c h3{margin:0;font-size:var(--t-m)}.lpage .sp-c .sp-d{margin:2px 0 0;color:var(--fg-2)}
.lpage .sp-c dl{margin:var(--s2) 0 0}.lpage .sp-c dd{margin:2px 0 var(--s2);color:var(--fg-2)}
.lpage .trip-more{margin:var(--s3) 0 var(--s5)}
.lpage .trip-d>summary h3{font-size:var(--t-m)}
.lpage .fold .facts{margin:0;padding:0;background:none;box-shadow:none}
.lpage .fold .boom{padding:0;background:none;box-shadow:none;margin:var(--s5) 0 0}
.lpage .fold .about p,.lpage .about p{max-width:68ch}
.lpage .pn{margin:var(--s6) 0 0}
/* the reading pages (main.info): every list a set of plain rows on hairlines, not boxes (Live's dashboard keeps its cards); a short
   line under the title; the long parts folded (.fold, above) */
main.info .fl,main.info .ul,main.info .hub,main.info .spots,main.info .nl,main.info .pn{gap:0 var(--s6)}
main.info .fl li,main.info .ul li,main.info .hub a,main.info .spot,main.info .place,main.info .nl li,main.info .steps li,main.info .nums li,main.info .card,main.info .pn a{
  padding:var(--s3) 0;border-radius:0;background:none!important;box-shadow:none!important;border:0;border-top:1px solid var(--line)}
main.info .hub a:hover,main.info .pn a:hover{background:none;color:var(--cool)}
main.info .hub a b{font-size:var(--t-m)}main.info .hub a span{font-size:var(--t-s)}
main.info .spot h3{font-size:var(--t-m);margin:0 0 2px}main.info .spot p{margin:0}
main.info>.sub{max-width:60ch;margin-bottom:var(--s5)}
main.info .fold{max-width:76ch}main.info .fold>summary h3{font-size:var(--t-m)}main.info .fold p{max-width:68ch}
main.info{font-size:16px}
main.info p,main.info li,main.info dd,main.info .fl span,main.info .fl time,main.info .fl a,main.info .hub a b,main.info .hub a span,main.info .spot h3,main.info .sp-d,main.info h3,main.info .fold>summary h3{font-size:16px}
main.info .muted,main.info .src,main.info .sp-o,main.info dt,main.info .sp-src li,main.info .upd,main.info .cred,main.info .upd2,main.info .nsrc,main.info .foot{font-size:var(--t-xs)}
main.info h2,main.info .fold>summary h2{font-size:20px}
main.info summary,main.info .crumb,main.info figcaption{font-size:16px}
main.info .short{list-style:none;margin:0 0 var(--s5);padding:0;display:grid;gap:var(--s2)}
main.info .short li{padding-left:22px;position:relative;font-size:var(--t-m);color:var(--fg)}
main.info .short li::before{content:"";position:absolute;left:2px;top:.6em;width:8px;height:8px;border-radius:50%;background:var(--go)}
main.info>.acts{display:flex;flex-direction:column;align-items:flex-start;gap:var(--s2);margin:0 0 var(--s5)}
main.info .ul li .q{flex:none}
main.info .srcs{list-style:none;margin:0 0 var(--s5);padding:0;display:grid;gap:0 var(--s6)}
@media (min-width:900px){main.info .srcs{grid-template-columns:repeat(2,minmax(0,1fr))}}
main.info .srcs li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 16px;padding:var(--s3) 0;border-top:1px solid var(--line)}
main.info .srcs span{color:var(--fg-2)}main.info .srcs a{display:inline-flex;align-items:center;min-height:44px}main.info .srcs li{align-items:center;padding:0}
main.info .ul.prov .lchip{background:none;box-shadow:none;padding:0;min-height:0}
main.info .alt{display:flex;flex-wrap:wrap;gap:0 var(--s5);margin:0}
main.info .acts{display:flex;flex-direction:column;align-items:flex-start;gap:var(--s2)}
main.info .pv .lchip{background:none;box-shadow:none;padding:0}
main.info .pcal{margin:var(--s3) 0 0}main.info .pcal+.muted{margin:0}
main.info .facts{background:none;box-shadow:none;padding:0}
main.info .nfresh{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0 var(--s4);margin:0 0 var(--s4)}
main.info #newsShow{min-height:44px;padding:0;background:none;box-shadow:none;border:0;color:var(--cool);font:500 16px/1.3 Barlow,'Barlow Fallback',system-ui,sans-serif}
main.info #newsShow:disabled{display:none}main.info .nfresh{min-height:44px;margin:0 0 var(--s3)}
main.info .ntop{display:grid;gap:6px;margin:0 0 var(--s5)}
main.info .sfacts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:var(--s3) var(--s5)}
main.info .sfacts>div:first-child{grid-column:1/-1;border:0!important;padding:0!important}
main.info .sfacts>div:first-child dt{font-size:var(--t-s);color:var(--fg-2)}
main.info .sfacts>div:first-child dd{font:600 clamp(56px,10vw,88px)/1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif}
main.info .sfacts>div:not(:first-child) dd span{display:none}
@media (max-width:640px){main.info .sfacts{grid-template-columns:repeat(3,minmax(0,1fr))!important}main.info .sfacts>div{padding:0!important;border:0!important}}
main.info .lvlead{margin:var(--s4) 0 0}main.info #issPass a{display:inline-flex;align-items:center;min-height:44px}main.info .lvlead .lvc{margin:0}main.info .lv-hero{margin-top:var(--s6)}
main.info .lvc{background:none!important;box-shadow:none!important;border-radius:0;padding:var(--s4) 0 0!important;border-top:1px solid var(--line)}main.info .lvgrid{gap:var(--s5) var(--s6)}
main.info .ntop a{font:600 clamp(32px,4vw,44px)/1.1 'Barlow Condensed','Barlow Condensed Fallback',system-ui,sans-serif;color:var(--fg);text-decoration:none;max-width:30ch}
main.info .ntop a:hover{color:var(--cool)}
main.info .ntop p{color:var(--fg-2);max-width:62ch}
main.info .news .ns h3{margin:var(--s4) 0 0;font-size:16px;color:var(--fg-2)}
/* Live: today's Earth is a small disc beside its line on a phone, so the dashboard starts on the first screen; no box around it */
main.info .lv-hero{background:none;box-shadow:none;padding:0}
@media (max-width:899px){main.info .lv-hero{grid-template-columns:120px minmax(0,1fr);align-items:center;gap:var(--s4)}main.info .lv-disk img{width:120px;height:auto}main.info .lv-hero .lvc-big{font-size:20px}main.info .lv-hero .lvc-line{display:none}}
/* News: the headline and its publisher; the first line of the story only from 700 px */
@media (max-width:699px){main.info .nl li p,main.info .ntop p{display:none}}main.info .big{font-size:20px;line-height:1.35}
main.info .muted,main.info .src,main.info .sp-o,main.info .fl span,main.info .fl time,main.info .hub a span{color:var(--fg-2)}
/* simple2: the launch page in two blocks. On a phone the first (lp-key) fills the first screen: the name at the top, the countdown, the
   one line view, the main button at the foot where a thumb is; the second (lp-meta) starts on the next screen */
.lpage .lp-key{display:flex;flex-direction:column}
.lpage .lp-key h1{margin-top:var(--s3)}
.lpage .lp-meta{margin-top:var(--s5)}
.lpage .lp-meta .kick{margin:0 0 var(--s2)}
.lpage .lp-meta .alt{margin-top:var(--s3)}
.lpage .lu-place{margin:2px 0 0;color:var(--fg-2);font-size:var(--t-s)}
#luMore:empty{display:none}#luMore .lu-r{margin:0 0 var(--s2)}
@media (max-width:640px){
  .lpage .lp-key{min-height:calc(100svh - 230px - env(safe-area-inset-bottom,0px));justify-content:flex-start;gap:var(--s4)}
  .lpage .lp-key>.acts{margin-top:auto}
  .lpage .lp-meta{margin-top:var(--s6)}
}
@media (max-width:640px){.lpage .lp-head .acts .btn.pri{align-self:stretch}.lpage .lu-in{max-width:none}}
.lpage main{font-size:16px}
.lpage .crumb,.lpage .sub,.lpage .kick,.lpage .sp-c h3,.lpage .sp-d,.lpage .q,.lpage p,.lpage li,.lpage dd{font-size:16px}
.lpage .lp-body h2,.lpage .fold>summary h2,.lpage .trip h2,.lpage .lday-s{font-size:20px}
.lpage .trip-key b,.lpage .lu-v b{font-size:20px}
.lpage .lp-head .cd{font-size:28px}
.lpage .src,.lpage .upd,.lpage dt,.lpage .trip-key span,.lpage .trip-key i,.lpage .btn small,.lpage .muted,.lpage .lday-k,.lpage .trust{font-size:var(--t-xs)}
.lpage .upd,.lpage .upd time,.lpage .src,.lpage .muted,.lpage dt,.lpage .trust,.lpage .trust span,.lpage .trust i,.lpage .trip-key span,.lpage .trip-key i{color:var(--fg-2)}
.lpage .btn.pri,.lpage .btn.pri small{color:var(--fg)}.lpage .btn.pri small{opacity:.85}
.lpage .lu-in .btn{background:none;box-shadow:inset 0 0 0 1px var(--line);color:var(--fg)}
.lpage .pn a{background:none;box-shadow:none;border-top:1px solid var(--line);border-radius:0;padding:var(--s3) 0}
.lpage .pn span{color:var(--fg-2)}
.lpage .lu-how{margin:var(--s5) 0 0}.lpage .lu-how h3{margin:0 0 var(--s2);font-size:16px}.lpage .lu-how p{max-width:68ch;color:var(--fg-2)}
/* Phase 12 M4: the Look Up verdict is the hero of a launch page (a card with the Next accent on its edge and a large verdict word) and the three key facts are cards */
.lpage .lu{padding:var(--s4,16px) var(--s5,20px);border-radius:var(--rc,16px);background:var(--card);box-shadow:inset 3px 0 0 var(--ac-next),inset 0 1px 0 rgba(255,255,255,.05)}
.lpage .lu-v b{font-size:clamp(32px,7vw,44px);line-height:1}
.lpage .lu-zip label{color:var(--ac-next);font-weight:600}
.lpage .trip-key{gap:12px;margin:var(--s4,16px) 0}
.lpage .trip-key>div{padding:14px 16px;border-radius:var(--rc,16px);background:var(--card);box-shadow:inset 0 1px 0 rgba(255,255,255,.05);border:0}
@media (min-width:700px){.lpage .trip-key>div,.lpage .trip-key>div:first-child{padding:14px 16px;border:0}}
.lpage .trip-key b{font-size:clamp(22px,4vw,28px)}
"""

# From 15 minutes before liftoff to 30 after, Watch live is the main button and the reminder a quiet link (the build wrote the page earlier,
# with Set reminder first): the same rule as the radar's liveOf
JS += """(function(){var a=document.querySelector('.acts[data-live]');if(!a)return;var t=Date.parse(a.getAttribute('data-live'));if(isNaN(t))return;
function chk(){var s=(t-Date.now())/1000;if(s>900){setTimeout(chk,Math.min(60000,(s-900)*1000));return}if(s<-1800)return;
var w=document.querySelector('.lp-head [data-watch]'),r=a.querySelector('.btn.pri[data-rem]'),p=document.querySelector('.lp-head .alt');if(!w||!r||!p)return;
var n=document.createElement('a');n.className='btn pri';n.href=w.href;n.target='_blank';n.rel='noopener';n.appendChild(document.createTextNode('Watch live'));
var sm=document.createElement('small');sm.textContent=w.getAttribute('data-src')||'';n.appendChild(sm);n.setAttribute('data-watch','');
var q=document.createElement('a');q.className='q';q.href=r.getAttribute('href');q.setAttribute('download',r.getAttribute('download')||'');q.setAttribute('data-rem','');q.textContent='Add to calendar';
a.replaceChild(n,r);p.replaceChild(q,w)}chk()})();
"""
# A link into a folded section opens it (Part B: About's #view, Privacy's #log and #account live inside a fold)
JS += """(function(){function go(){var h=location.hash.slice(1);if(!h)return;var t=document.getElementById(h);if(!t)return;var d=t.closest('details');if(d&&!d.open){d.open=true;t.scrollIntoView()}}
go();addEventListener('hashchange',go)})();
"""
# A link to a launch page that is gone (the launch left the feed) still opens that launch on the radar if it is there.
JS += """(function(){var m=location.pathname.match(/^\\/(?:launch|sky)\\/([A-Za-z0-9_-]{1,80})\\/?$/),g=document.getElementById('nfGo');if(!m||!g)return;
g.href='/?launch='+m[1];g.textContent='Find this launch on Astro Radar';location.replace(g.href)})();
"""


def build_pages(dist, feed, providers, now, helpers, model_js, mark_svg, extra_head=None):
    """Writes the launch pages and the shared files; returns (count, largest page in bytes)."""
    import shutil, urllib.parse
    global AUTH
    AUTH = helpers.get("auth")  # before any page is written: every header carries the account control when sign in is on
    extra_head = extra_head or {}
    ctx = dict(helpers, providers=providers, now=now, ranges=ranges(model_js), astro="https://astrosocial.io",
               q=lambda s: urllib.parse.quote(str(s), safe=""), csp=extra_head.get("csp", ""), manifest=extra_head.get("manifest", ""))
    # Go watch (gowatch.py): the viewing places and the scrub odds, for Plan your trip on each launch page and the guide pages
    import gowatch
    ctx.update(gowatch=gowatch.load(), mi=mi, sky_reach=sky_reach, dirs=DIRS)
    __import__("rocket_pages").add_feed_only(feed, [p for p in providers.values() if isinstance(p, dict)])
    gen = feed.get("generated") or ""
    try:
        g = datetime.fromisoformat(gen.replace("Z", "+00:00")).astimezone(timezone.utc)
        ctx["generated"] = g.strftime("%b ") + str(g.day) + f", {g.hour % 12 or 12}:{g.minute:02d} {'AM' if g.hour < 12 else 'PM'} UTC"
        ctx["generated_html"] = tloc(g, ctx["generated"], "d")
    except (ValueError, AttributeError):
        ctx["generated"] = "the last update"
        ctx["generated_html"] = "the last update"
    ctx["gen_iso"] = gen
    # the change log scripts/changelog.py writes next to launches.json (None when this build has none: the pages then leave it out)
    try:
        ctx["changes"] = (json.loads((dist / "changes.json").read_text(encoding="utf-8")).get("launches") or {})
    except (OSError, ValueError, AttributeError):
        ctx["changes"] = None
    try:
        stamp = datetime.fromisoformat(gen.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        stamp = now
    events = []
    base = dist / "launch"
    if base.exists():
        shutil.rmtree(base)  # launches that left the feed lose their page (404.html sends those links to the radar)
    made, biggest, urls = [], 0, []
    global AREAS
    try:
        AREAS = json.loads((pathlib.Path(__file__).resolve().parent / "assets/earth/areas/areas.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        AREAS = []
    import calendar_feeds
    ctx["padcal"] = calendar_feeds.pad_files(calendar_feeds.calendar_launches(feed))
    ctx["padpages"] = {calendar_feeds.pad_slug(f["pad"]) for f in feed.get("launches") or []
                       if isinstance(f, dict) and (f.get("pad") or {}).get("n") and f.get("utc") and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(f.get("id") or ""))}
    ok = lambda f: isinstance(f, dict) and ID_OK.fullmatch(str(f.get("id") or "")) and f.get("mis") and f.get("veh") and f.get("utc")
    up = sorted((f for f in feed.get("launches") or [] if ok(f)), key=lambda f: f["utc"])
    ctx["nbr"] = {f["id"]: (up[i - 1] if i else None, up[i + 1] if i + 1 < len(up) else None) for i, f in enumerate(up)}
    nxt0 = next((f for f in up if f.get("st") != "flight"), None)
    for f in feed.get("recent") or []:
        if ok(f) and f["id"] not in ctx["nbr"]:
            ctx["nbr"][f["id"]] = (None, nxt0)
    # Find and share (cities.py): the views from the big cities and which flown launches get a What was that in the sky? page, before the
    # launch pages, which link them
    import cities
    cities.prepare(dist, feed, ctx, fetch=os.environ.get("VIEWS_FETCH", "1") != "0")
    for kind, items in (("up", feed.get("launches") or []), ("past", feed.get("recent") or [])):
        for f in items:
            try:
                if not has_page(f):
                    continue
                when = datetime.fromisoformat(f["utc"].replace("Z", "+00:00"))
            except (KeyError, TypeError, ValueError, AttributeError):
                continue
            if f["id"] in made:
                continue
            d = base / f["id"]
            d.mkdir(parents=True, exist_ok=True)
            g = logo_of(f, providers, ctx.get("others") or [])
            ctx["share_id"] = f["id"] if share_image(f, when, d / "share.jpg", g.get("n"), g.get("logo"), card_note(f, kind, ctx)) else None
            if ctx["share_id"]:  # the square card for X and Instagram, beside it
                share_image(f, when, d / "share-square.jpg", g.get("n"), g.get("logo"), card_note(f, kind, ctx), square=True)
            out = page(f, when, kind, ctx)
            (d / "index.html").write_text(out, encoding="utf-8")
            if kind == "up":
                opts = helpers["watch_opts"](f, providers)
                w = opts[0]["url"] if opts else ((providers.get(f.get("prov")) or {}).get("site") or SITE)
                ev = ics_event(f, when, w, stamp)
                (d / "launch.ics").write_bytes(ics_calendar([ev]).encode("utf-8"))
                if f.get("st") != "flight":
                    events.append(ev)
            biggest = max(biggest, len(out.encode("utf-8")))
            made.append(f["id"])
            urls.append(f"{SITE}launch/{f['id']}/")
    # the calendar subscription: every upcoming launch, two alerts each; a calendar app polls it (webcal://astroradar.io/launches.ics)
    (dist / "launches.ics").write_bytes(ics_calendar(events, "Astro Radar launches").encode("utf-8"))
    # a calendar per pad and per provider (calendar_feeds.py), the same events as launches.ics, so they update on slips the same way
    import calendar_feeds
    urls += [SITE + u for u in calendar_feeds.write(dist, feed, providers, events, now)]
    import signin_page
    write_icons(dist)
    (dist / "offline.html").write_text(offline_page(), encoding="utf-8")
    import stats_page
    # without its comments, which are notes for the source (the same as the main page's inline CSS, build.css_bare)
    (dist / "launch.css").write_text(re.sub(r"/\*.*?\*/", "", CSS + FLOW_CSS + A11Y_CSS + __import__("feeds_page").CSS + __import__("embed_page").CSS + __import__("wall_page").CSS + stats_page.CSS + __import__("people_page").CSS + __import__("skyevents_page").CSS + __import__("missions_page").CSS + __import__("compare_page").CSS + __import__("satellites_page").CSS + __import__("academy_pages").CSS + __import__("academy_lessons").CSS + __import__("map_page").CSS + __import__("academy_glossary").CSS + __import__("teachers_page").CSS + __import__("press_page").CSS + __import__("replays_page").CSS + __import__("flagship").CSS + PRINT_CSS + (_auth.CSS + signin_page.CSS if AUTH else "") + SIMPLE_CSS + (_alerts.CSS if _alerts.ON else ""), flags=re.S), encoding="utf-8")
    (dist / "launch.js").write_text(JS, encoding="utf-8")
    if (dist / "design.js").exists():  # the design switch is gone (design A is the only design)
        (dist / "design.js").unlink()
    shutil.copyfile(HERE / "src" / "lookup.js", dist / "lookup.js")
    shutil.copyfile(HERE / "src" / "night.js", dist / "night.js")
    shutil.copyfile(HERE / "src" / "tonight.js", dist / "tonight.js")
    shutil.copyfile(HERE / "src" / "wallpaper.js", dist / "wallpaper.js")
    shutil.copyfile(HERE / "src" / "mycard.js", dist / "mycard.js")
    shutil.copyfile(HERE / "src" / "trip.js", dist / "trip.js")
    shutil.copyfile(HERE / "src" / "going.js", dist / "going.js")
    shutil.copyfile(HERE / "src" / "night.css", dist / "night.css")
    (dist / "mark.svg").write_text(mark_svg, encoding="utf-8")
    (dist / "404.html").write_text(NOT_FOUND, encoding="utf-8")
    # /ksc/ was the Florida page, the Space Coast guide twice: it now sends people to /spacecoast/, so its printed QR code (assets/ksc-qr.png,
    # made by scripts/make_qr.py, shown on the Space Coast page) keeps working; it is left out of the sitemap
    (dist / "ksc").mkdir(exist_ok=True)
    (dist / "ksc" / "index.html").write_text(moved_page("spacecoast/", "Watch a launch from the Space Coast"), encoding="utf-8")
    if (HERE / "assets" / "ksc-qr.png").exists():
        shutil.copyfile(HERE / "assets" / "ksc-qr.png", dist / "ksc" / "qr.png")
    # the printable flyer for the Space Coast (scripts/make_flyer.py), linked from the Space Coast page
    if (HERE / "assets" / "flyer" / "astro-radar-space-coast.pdf").exists():
        (dist / "flyer").mkdir(exist_ok=True)
        shutil.copyfile(HERE / "assets" / "flyer" / "astro-radar-space-coast.pdf", dist / "flyer" / "astro-radar-space-coast.pdf")
    # About, Privacy and Data sources (info_pages.py), quiet pages on the same stylesheet
    import info_pages
    ctx.update(top_nav=top_nav, site_footer=site_footer, crumb=crumb, space_switch=space_switch, astro_link=astro_link, page_title=page_title, short_name=short_name, when_lines=when_lines, logo=lambda f: logo_chip(
        logo_of(f, providers, ctx.get("others") or []), ctx["ratios"], "card", brand=False))
    urls += info_pages.write_all(dist, ctx, mi, ctx["ranges"], feed)
    urls += __import__("press_page").write_all(dist, ctx, info_pages.page, feed, now)
    urls += __import__("embed_page").write_all(dist, ctx, info_pages.page, feed, now)   # Phase 17 D1
    urls += __import__("wall_page").write_all(dist, ctx, info_pages.page, feed, now)   # Phase 17 D3
    urls += __import__("feeds_page").write_all(dist, ctx, info_pages.page, feed)   # Phase 17 D2: /feed/, Atom and JSON Feed
    urls += __import__("academy_pages").write_all(dist, ctx, info_pages.page, feed)
    import academy_glossary
    (dist / "academy" / "glossary").mkdir(parents=True, exist_ok=True)
    (dist / "academy" / "glossary" / "index.html").write_text(academy_glossary.page(ctx, info_pages.page), encoding="utf-8")
    urls.append(SITE + "academy/glossary/")
    (dist / "academy" / "flashcards").mkdir(parents=True, exist_ok=True)
    (dist / "academy" / "flashcards" / "index.html").write_text(academy_glossary.flash_page(ctx, info_pages.page), encoding="utf-8")
    urls.append(SITE + "academy/flashcards/")
    urls += __import__("teachers_page").write_all(dist, ctx, info_pages.page)
    # Launch statistics (/stats/, stats_page.py): this year from Launch Library 2's own record (data/history/stats.json), with its date
    # the record refreshes itself at most once a week in the deploy, inside Launch Library's free limit (stats_refresh.py, Part D)
    stats_path = __import__("stats_refresh").record(dist)
    urls += stats_page.write_all(dist, ctx, info_pages.page, stats_path)
    # Sky events (skyevents_page.py): meteor showers, eclipses and the Moon from sourced dates
    urls += __import__("skyevents_page").write_all(dist, ctx, _family("sp", info_pages.page), now)
    # the sign in page, only when sign in is on (not in the sitemap: noindex); an old copy goes when it is off
    if AUTH:
        (dist / "signin").mkdir(exist_ok=True)
        (dist / "signin" / "index.html").write_text(signin_page.page(ctx, AUTH), encoding="utf-8")
    elif (dist / "signin").exists():
        shutil.rmtree(dist / "signin")
    # the provider pages (provider_pages.py): /provider/ and /provider/<key>/ for each provider in providers.json
    import provider_pages
    ctx.update(STATUS=STATUS, RESULT=RESULT)
    urls += provider_pages.write_all(dist, [p for p in providers.values() if isinstance(p, dict)], feed, ctx, info_pages.page)
    # rocket pages (rocket_pages.py): /rocket/ and /rocket/<slug>/ from Launch Library's own specs (data/rockets.json) and the feed
    import rocket_pages
    urls += rocket_pages.write_all(dist, feed, ctx, info_pages.page, [p for p in providers.values() if isinstance(p, dict)])
    # the archive (archive_pages.py): the last 12 months of flown launches from Launch Library's own record
    import archive_pages
    urls += archive_pages.write_all(dist, feed, ctx, info_pages.page, [p for p in providers.values() if isinstance(p, dict)], stats_path)
    # the year in launches (year_page.py, Phase 18 E1): every flown launch of the record's year, after the archive so it can link its months
    urls += __import__("year_page").write_all(dist, ctx, info_pages.page, stats_path)
    # This week in launches (week_pages.py): the last 7 days and the next 7 from the feed
    import week_pages
    urls += week_pages.write_all(dist, feed, ctx, info_pages.page, [p for p in providers.values() if isinstance(p, dict)])
    # Launch replays (replays_page.py, Phase 18 E3): the official webcasts of the last 7 days with a provider filter
    urls += __import__("replays_page").write_all(dist, feed, ctx, info_pages.page, providers, [d.name for d in (dist / "launch").iterdir()] if (dist / "launch").exists() else ())
    # George's review (review_page.py, Phase 19 A2): a private list, noindex, linked from nowhere, so it adds no sitemap address
    __import__("review_page").write(dist, ctx, info_pages.page)
    # Corrections (corrections_page.py): launch times that moved and our own fixes
    import corrections_page
    urls += corrections_page.write(dist, feed, ctx, info_pages.page, sys.modules[__name__])
    broke_page(dist, ctx)   # Tell us what broke (Phase 19 C3): linked from every footer, noindex, so no sitemap address
    # Live from space and Space news (space_pages.py): real NASA, NOAA, CelesTrak and Spaceflight News data with its source and time; their
    # scripts (live.js, news.js) and the model for the ISS pass (model.js, the same ORB as the main page's) sit next to them
    import space_pages
    ctx.update(mi=mi, root=HERE)
    urls += space_pages.write_all(dist, feed, ctx, _family("sp", info_pages.page))
    # Go watch: the first launch guide, Vandenberg, Starbase, a page per pad and What was that in the sky? (gowatch.py)
    import calendar_feeds
    urls += gowatch.write_all(dist, feed, ctx, info_pages.page, calendar_feeds.pad_slug)
    # See launches from your city and What was that in the sky? per flown launch (cities.py)
    urls += cities.write_all(dist, feed, ctx, info_pages.page, sys.modules[__name__])
    # Site search (search_site.py): the page; the index is written after the Spanish twin (build.py)
    import search_site
    (dist / "search").mkdir(exist_ok=True)
    (dist / "search" / "index.html").write_text(search_site.page(ctx, info_pages.page), encoding="utf-8")
    for f in ("search.js", "search.css", "fxb.js", "fxb.css", "fx.js", "fx.css"):  # the effects search.js loads after load: fxb for everyone (Phase 21), fx only with the preview switch (Phase 20, docs/FX.md)
        shutil.copyfile(HERE / "src" / f, dist / f)
    # Support Radar (support_page.py): only with a payment link set
    import support_page
    if support_page.ON:
        (dist / "support").mkdir(parents=True, exist_ok=True)
        (dist / "support" / "index.html").write_text(support_page.page(ctx, info_pages.page), encoding="utf-8")
        urls.append(SITE + "support/")
    # Launch sites map (map_page.py): every pad with a launch in the feed
    import map_page
    (dist / "map").mkdir(parents=True, exist_ok=True)
    (dist / "map" / "index.html").write_text(map_page.page(feed, ctx, info_pages.page, now, {"slug_of": calendar_feeds.pad_slug, "region_of": gowatch.region_of, "short_name": short_name, "tloc": tloc}), encoding="utf-8")
    urls.append(SITE + "map/")
    shutil.copyfile(HERE / "src" / "map.js", dist / "map.js")
    # Compare rockets (compare_page.py, Phase 15 M5)
    import compare_page
    if len(compare_page.pool(feed, now)) >= 2:
        (dist / "compare").mkdir(parents=True, exist_ok=True)
        (dist / "compare" / "index.html").write_text(compare_page.page(feed, ctx, info_pages.page, now), encoding="utf-8")
        urls.append(SITE + "compare/")
        shutil.copyfile(HERE / "src" / "compare.js", dist / "compare.js")
    # Satellites tonight (satellites_page.py, Phase 15 M6): the stations' passes over the visitor's ZIP, worked out in the browser from the elements in the page
    import satellites_page
    (dist / "satellites").mkdir(parents=True, exist_ok=True)
    (dist / "satellites" / "index.html").write_text(satellites_page.page(feed, ctx, info_pages.page, now), encoding="utf-8")
    urls.append(SITE + "satellites/")
    shutil.copyfile(HERE / "src" / "satellites.js", dist / "satellites.js")
    # Remember it (logbook_pages.py): Your launches, and the log's scripts next to the pages
    import logbook_pages
    (dist / "logbook").mkdir(parents=True, exist_ok=True)
    (dist / "logbook" / "index.html").write_text(logbook_pages.logbook_page(ctx, info_pages.page), encoding="utf-8")
    urls.append(SITE + "logbook/")
    for f in ("logcore.js", "logbook.js"):
        shutil.copyfile(HERE / "src" / f, dist / f)
    # Missions now (missions_page.py): where NASA's active missions are, from JPL Horizons (data/missions.json, refreshed in the deploy)
    import missions_page
    urls += missions_page.write_all(dist, ctx, _family("sp", info_pages.page), now, missions_page.refresh(now))
    for f in ("live.js", "news.js", "model.js", "moon.js", "skyevent.js", "replays.js", "academy.js", "thisday.js", "calendar.js", "flashcards.js"):
        shutil.copyfile(HERE / "src" / f, dist / f)
    # "This day in space": the entries the page reads for today's date (data/thisday.json, each with its NASA source)
    _td = json.loads((HERE / "data/thisday.json").read_text(encoding="utf-8"))["entries"]
    (dist / "thisday.json").write_text(json.dumps([{k: e[k] for k in ("md", "year", "text", "es", "url", "title")} for e in _td], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # the ISS card's world map (NASA Blue Marble through GIBS, darkened; assets/live/SOURCES.md)
    (dist / "live").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "assets/live/world-960.webp", dist / "live/world-960.webp")
    # Phase 11 M9: the pages of More (Providers, Statistics, Your launches, About, Privacy, Data sources, Support) carry class mo, the Astro page as: each gets
    # its accent and a header band (the M9 block in SIMPLE_CSS); done once here, after every page is written, so no writer has to know
    for _cls, _pat in (("gw", ["see/index.html", "see/*/index.html", "sky/*/index.html"]), ("as", ["astro/index.html"]), ("mo", ["about/index.html", "privacy/index.html", "data/index.html", "stats/index.html", "logbook/index.html", "support/index.html", "corrections/index.html", "provider/index.html", "provider/*/index.html"])):
        for _pg in _pat:
            for _f in dist.glob(_pg):
                _t = _f.read_text(encoding="utf-8")
                if '<main class="info" id="main">' in _t:
                    _f.write_text(_t.replace('<main class="info" id="main">', '<main class="info %s" id="main">' % _cls, 1), encoding="utf-8")
    day = now.strftime("%Y-%m-%d")
    (dist / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n" for u in [SITE] + urls) + "</urlset>\n", encoding="utf-8")
    (dist / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    return made, biggest


def km_between(a_lat, a_lon, b_lat, b_lon):
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    dp, dl = p2 - p1, math.radians(b_lon - a_lon)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def offline_page():
    """What the service worker shows at any address that could not load (sw.js): a clear message and Try again, never a blank screen.
    Try again is a link to the same address (an empty href), so no script is needed; the bar's links still work for pages it saved."""
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">\n"
            "<meta name=\"robots\" content=\"noindex\">\n<title>Couldn't load · Astro Radar</title>\n<link rel=\"stylesheet\" href=\"/launch.css\">\n</head>\n<body>\n"
            + top_nav("") + "<main class=\"info oops\" id=\"main\">\n<h1>Couldn't load this page</h1>\n"
            "<p class=\"sub\">The connection dropped or is too slow right now. Your saved ZIP and reminders are still in this browser.</p>\n"
            "<p><a class=\"btn pri\" href=\"\">Try again</a></p>\n"
            "<p>Pages you opened before may still work offline, such as <a href=\"/\">the next launch</a>.</p>\n</main>\n</body>\n</html>\n")


def moved_page(to, title):
    """a page that moved: the browser goes on at once (no script, so the launch pages' policy holds), with a link for anything that does not"""
    e = html.escape
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            f"<meta http-equiv=\"refresh\" content=\"0;url=/{to}\">\n<meta name=\"robots\" content=\"noindex\">\n"
            f"<link rel=\"canonical\" href=\"{SITE}{to}\">\n<title>{e(title)} · Astro Radar</title>\n<link rel=\"stylesheet\" href=\"/launch.css\">\n</head>\n<body>\n"
            f"<main class=\"info\"><h1>{e(title)}</h1><p>This page moved: <a href=\"/{to}\">{e(title)}</a>.</p></main>\n</body>\n</html>\n")


def ics_text(v):
    return str(v).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def ics_fold(line):
    """Lines longer than 75 octets continue on the next line after a space (RFC 5545 3.1), never splitting a UTF-8 character."""
    out, cur, n = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if n + b > (75 if not out else 74):
            out.append(cur)
            cur, n = "", 0
        cur += ch
        n += b
    out.append(cur)
    return "\r\n ".join(out)


def ics_stamp(d):
    return d.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


ICS_EPOCH = datetime(2020, 1, 1, tzinfo=timezone.utc)


def ics_revision(f):
    """SEQUENCE and LAST-MODIFIED from the feed's lu (when Launch Library last changed the record): whole minutes since 2020, so a calendar
    that already has the event takes a changed time or status as an update of it (RFC 5545 3.8.7.4). 0 and none without lu.
    Ported as icsRev in app.js: change the two together."""
    try:
        lu = datetime.fromisoformat(str(f.get("lu")).replace("Z", "+00:00"))
    except ValueError:
        return 0, None
    return max(0, int((lu - ICS_EPOCH).total_seconds() // 60)), lu


def ics_event(f, when, watch_url, stamp):
    """One VEVENT in UTC (the Z suffix), so every calendar shows it in its own time zone. Two alerts: a day before and 30 minutes before.
    STATUS is TENTATIVE while the time is to be confirmed or on hold, else CONFIRMED; SEQUENCE and LAST-MODIFIED come from ics_revision."""
    pad = (f.get("pad") or {}).get("full") or "Pad not announced yet"
    page = f"{SITE}launch/{f['id']}/"
    note = ("Time to be confirmed. " if f.get("st") == "tbd" else "") + f"Watch: {watch_url}\nLaunch times often move. Check {page} before you head out."
    lines = ["BEGIN:VEVENT", f"UID:{ics_text(f['id'])}@astroradar.io", f"DTSTAMP:{ics_stamp(stamp)}", f"DTSTART:{ics_stamp(when)}",
             f"DTEND:{ics_stamp(when + timedelta(minutes=30))}", f"SUMMARY:{ics_text(title_of(f.get('mis'), f.get('veh')) if undisclosed(f.get('mis')) else f['veh'] + ' launch · ' + f['mis'])}",
             f"LOCATION:{ics_text(pad)}", f"DESCRIPTION:{ics_text(note)}", f"URL:{page}",
             "STATUS:" + ("TENTATIVE" if f.get("st") in ("tbd", "hold") else "CONFIRMED"), f"SEQUENCE:{ics_revision(f)[0]}"]
    if ics_revision(f)[1]:
        lines.append(f"LAST-MODIFIED:{ics_stamp(ics_revision(f)[1])}")
    lines += [
             "BEGIN:VALARM", "TRIGGER:-P1D", "ACTION:DISPLAY", f"DESCRIPTION:{ics_text(f['veh'] + ' launch tomorrow')}", "END:VALARM",
             "BEGIN:VALARM", "TRIGGER:-PT30M", "ACTION:DISPLAY", f"DESCRIPTION:{ics_text(f['veh'] + ' launch in 30 minutes')}", "END:VALARM",
             "END:VEVENT"]
    return lines


def ics_calendar(events, name=None):
    head = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Astro Radar//Launches//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    if name:
        head += [f"X-WR-CALNAME:{ics_text(name)}", "X-WR-CALDESC:" + ics_text("Upcoming rocket launches from Astro Radar. Times often move; the feed updates every 30 minutes."),
                 "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H"]
    return "\r\n".join(ics_fold(x) for x in head + [l for ev in events for l in ev] + ["END:VCALENDAR"]) + "\r\n"
