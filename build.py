"""Builds dist/index.html from src/, data/ and assets/: one page plus the files next to it (dist/artifact.html carries what it needs inline)."""
import base64, html, json, os, pathlib, re, shutil, urllib.parse
from datetime import datetime, timedelta, timezone


def b36(n):
    d, s, m = "0123456789abcdefghijklmnopqrstuvwxyz", "", abs(n)
    while True:
        s, m = d[m % 36] + s, m // 36
        if not m:
            return ("-" if n < 0 else "") + s


def delta(values):
    out, prev = [], 0
    for v in values:
        out.append(b36(v - prev))
        prev = v
    return ",".join(out)


def pack_zips(raw):
    """ZIP table as base 36 deltas (v2): about 40% smaller gzipped. app.js unpacks it at load."""
    z = json.loads(raw)
    codes = [int(z["z"][i:i + 5]) for i in range(0, len(z["z"]), 5)]
    return json.dumps({"v": 2, "z": delta(codes), "a": delta(z["a"]), "o": delta(z["o"]), "c": delta(z["c"]), "n": z["n"]},
                      separators=(",", ":"), ensure_ascii=False)


def zip_entry(raw, code):
    """One ZIP as the page's place object (zipInfo in app.js). The page starts on the default ZIP before zips.json arrives."""
    z = json.loads(raw)
    i = next(k for k in range(len(z["a"])) if z["z"][k * 5:k * 5 + 5] == code)
    city = z["n"][z["c"][i]]
    return {"zip": code, "lat": z["a"][i] / 100, "lon": z["o"][i] / 100, "city": city, "st": city[-2:], "short": city.split(",")[0]}


# Barlow and Barlow Condensed, latin subset, only the weights the page uses (SIL Open Font License). Self hosted; the page preloads the ones the first screen needs.
FONTS = [("Barlow", 400, "barlow-400"), ("Barlow", 500, "barlow-500"), ("Barlow", 600, "barlow-600"),
         ("Barlow Condensed", 500, "barlow-condensed-500"), ("Barlow Condensed", 600, "barlow-condensed-600")]
FONT_FIRST = ("barlow-500", "barlow-600", "barlow-condensed-500", "barlow-condensed-600")  # the first screen: the mission line, kicker and Watch source are 500 (400 is barely there on a phone; it waited, and with it the largest paint)
FONT_FACE = "".join(f"@font-face{{font-family:'{n}';font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{f}.woff2) format('woff2')}}\n" for n, w, f in FONTS)
FONT_LINKS = "".join(f'<link rel="preload" as="font" type="font/woff2" href="fonts/{f}.woff2" crossorigin>\n' for f in FONT_FIRST)
# The hosted artifact has no files beside it, so it keeps the Google Fonts stylesheet.
GOOGLE = "https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@500;600&display=swap"
ART_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             f'<link rel="stylesheet" href="{GOOGLE}" media="print" onload="this.media=\'all\'">\n<noscript><link rel="stylesheet" href="{GOOGLE}"></noscript>')


# The page fills the hero text in when its script runs, which moves everything below it. With the feed inlined, the build writes the first
# launch's text into the static HTML instead, as the script would (renderHero, setDataNote in app.js), so the first paint is final.
STATUS = {"go": ("s-go", "Go for launch"), "tbd": ("s-tbd", "Time to be confirmed"), "hold": ("s-hold", "On hold"), "flight": ("s-go", "Launched")}
US_ABBR = {"EST", "EDT", "CST", "CDT", "MST", "MDT", "PST", "PDT", "AKST", "AKDT", "HST", "HDT"}


def first_launch(feed, now):
    """The launch the page shows first: the first valid one that has not left more than 30 minutes ago (applyFeed). That cut is made when
    the page opens, and a build is opened 15 minutes after it was made on average (the feed is rebuilt every 30), so it is made 15 minutes
    early here: a launch that leaves the list in between is then the one case where the script changes the hero's text (hero_window
    hides main until boot for it)."""
    for f in feed.get("launches", []):
        try:
            when = datetime.fromisoformat(f["utc"].replace("Z", "+00:00"))
            pad = f["pad"]
            if when > now - timedelta(minutes=15) and isinstance(pad["lat"], (int, float)) and isinstance(pad["lon"], (int, float)) and f["veh"] and f["mis"]:
                return f, when
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return None, None


def when_text(when, tzname):
    """'Fri, Oct 30 · 11:42 PM EDT' as Intl formats it in en-US for a US zone or UTC; None when the zone cannot be read."""
    from zoneinfo import ZoneInfo
    try:
        local = when.astimezone(ZoneInfo(tzname or "UTC"))
    except Exception:
        return None
    ab = local.strftime("%Z")
    if not (tzname == "UTC" or ((tzname or "").startswith("America/") or tzname == "Pacific/Honolulu") and ab in US_ABBR):
        return None
    hour = local.hour % 12 or 12
    return f"{local.strftime('%a, %b')} {local.day} · {hour}:{local.minute:02d} {'AM' if local.hour < 12 else 'PM'} {ab}"


def safe_url(u):
    return u if isinstance(u, str) and re.fullmatch(r"https://[^\s\"'<>]+", u) else None


def src_of(u, name):
    """Port of srcOf in app.js: what to call the place a link streams from."""
    m = re.match(r"https://([^/?#]+)", u)
    h = re.sub(r"^www\.", "", m.group(1)) if m else ""
    if re.search(r"(^|\.)(youtube\.com|youtu\.be)$", h):
        return "YouTube"
    if re.search(r"(^|\.)(x|twitter)\.com$", h):
        return f"{name} on X"
    return "NASA+" if h == "plus.nasa.gov" else h


def same_url(a, b):
    """Port of sameUrl in app.js."""
    x, y = urllib.parse.urlsplit(a), urllib.parse.urlsplit(b)
    return x.netloc.lower() == y.netloc.lower() and x.path.rstrip("/") == y.path.rstrip("/") and x.query == y.query


def watch_opts(f, providers):
    """Port of watchOpts in app.js: the launch's own webcast (main), else the provider's live page; alt is that page when it differs."""
    prov = providers.get(f.get("prov")) or f.get("pv") or {"n": "Launch provider"}
    name = str(prov.get("n") or "Launch provider")
    own, page = safe_url(f.get("vid")), safe_url(prov.get("live"))
    a = {"url": own, "src": f.get("vsrc") or src_of(own, name), "own": True} if own else None
    b = {"url": page, "src": prov.get("liveSrc") or src_of(page, name), "own": False, "name": name} if page else None
    if a and b and same_url(a["url"], b["url"]):
        b = None
    return (a, b) if a else (b, None) if b else None


def is_live(f, when, now):
    """Port of liveOf in app.js: a launch in flight, or within 15 minutes before liftoff to 30 after (never a time still to be confirmed)."""
    if f.get("st") == "flight":
        return True
    if f.get("st") == "tbd":
        return False
    return timedelta(minutes=-30) <= when - now <= timedelta(minutes=15)


def css_bare(h):
    """the page's inline style blocks without their comments: the notes in src/template.html are for people reading the source, and they
    were about 8 KB of the 28 KB the inline CSS weighed gzipped, sent to every visitor before the first paint (tests/test_budget.py)"""
    return re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S) + m.group(3), h, flags=re.S)


DL_HEAD = '<script>if(/[?&]launch=/.test(location.search))document.documentElement.className="dl"</script>'
# never a blank screen: when the page's script fails before it has drawn the page, or has not finished 15 s after the page started,
# the page shows its "Couldn't load" line with Try again (#bootFail) and drops dl, so main shows what the build wrote (app.js sets __ok)
BOOT_WATCH = ('<script>(function(){var d=document.documentElement;function f(){if(!window.__ok){d.classList.add("bootfail");d.classList.remove("dl")}}'
              'window.addEventListener("error",function(e){if(!e.target||e.target===window)f()});setTimeout(f,15000)})()</script>')
# the Launches tab (nexttab) shows the list without the hero above it; a link to /#launches gets that from the first paint
TAB_HEAD = ('<script>(function(){var d=document.documentElement;if(/^#(launches|watch)$/.test(location.hash))d.classList.add("tab-l");'
            'try{if(!localStorage.getItem("radar.zip"))d.classList.add("nozip")}catch(e){d.classList.add("nozip")}'
            # Phase 20 (docs/FX.md): the preview switch, as search.js reads it, set before the first paint so the hero's one intro (F10) can run
            'try{var q=/[?&]fx=([01])(?:&|$)/.exec(location.search);if(q)localStorage.setItem("radar.fx",q[1]);var v=localStorage.getItem("radar.fx");'
            'if(v==="1"||(v!=="0"&&d.hasAttribute("data-fxon"))){d.classList.add("fx");if(!sessionStorage.getItem("radar.fxi")&&!matchMedia("(prefers-reduced-motion: reduce)").matches){'
            'sessionStorage.setItem("radar.fxi","1");d.classList.add("fx-intro");var x=function(){d.classList.remove("fx-intro")};'
            'addEventListener("pointerdown",x,{once:true});addEventListener("keydown",x,{once:true});setTimeout(x,1200)}}}catch(z){}})()</script>')


def hero_window(feed, f, when, now):
    """The span (ms since 1970) in which the page, once open, picks the launch the build wrote and shows it in the same live state: from
    30 minutes after the last usable launch listed before it (until then the page still shows that one) to 30 minutes after its own
    liftoff, or to 15 minutes before liftoff when it is not live yet (the Watch button then turns live and moves first)."""
    lo = None
    for g in feed.get("launches", []):
        if g is f:
            break
        try:
            if isinstance(g["pad"]["lat"], (int, float)) and isinstance(g["pad"]["lon"], (int, float)):
                w = datetime.fromisoformat(g["utc"].replace("Z", "+00:00"))
                lo = w if lo is None or w > lo else lo
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    hi = when + timedelta(minutes=30)
    if f.get("st") not in ("flight", "tbd") and not is_live(f, when, now):
        hi = min(hi, when - timedelta(minutes=15))
    ms = lambda d: int(d.timestamp() * 1000)
    return (ms(lo + timedelta(minutes=30)) if lo else 0), ms(hi)


def hero_static(page, feed, now, providers):
    """The page with the first launch's hero text, nav countdown name and Watch button already in the markup."""
    f, when = first_launch(feed, now)
    if not f:
        return page
    e = lambda x: html.escape(str(x), quote=False)

    def swap(old, new):
        nonlocal page
        assert page.count(old) == 1, old  # a template edit must update this list
        page = page.replace(old, new)
    st = STATUS.get(f.get("st"), STATUS["tbd"])
    swap('<span class="status s-go" id="heroStatus">Go for launch</span>', f'<span class="status {st[0]}" id="heroStatus">{st[1]}</span>')
    import launch_pages
    if launch_pages.govt(f.get("mt"), f.get("mis")):  # hidden in the markup; a government launch shows it from the first paint
        swap('id="heroGov" title="Launch Library lists this as a government or national security launch" hidden>', 'id="heroGov" title="Launch Library lists this as a government or national security launch">')
    gen = datetime.fromisoformat(feed["generated"].replace("Z", "+00:00"))
    m = max(0, round((now - gen).total_seconds() / 60))
    ago = f"{m} min ago" if m < 60 else f"{round(m / 60)} h ago" if m < 2880 else f"{round(m / 1440)} days ago"
    # the data tag shows only when the data is over an hour old (setDataNote in app.js)
    swap('<span class="dtag" id="dataTag">Sample data</span>', f'<span class="dtag live" id="dataTag"{" hidden" if m < 60 else ""}>Live data · updated {ago}</span>')
    # the headline: the launch's own name, or the rocket and the word Launch for a payload not disclosed (title_of, ORB.title in app.js)
    head = launch_pages.title_of(f["mis"], f["veh"])
    swap('<h1 id="heroTitle" style="--n:8">Starlink</h1>', f'<h1 id="heroTitle" style="--n:{len(head)}">{e(head)}</h1>')
    # the line under the title (the rocket and the pad; Payload not disclosed, muted, in place of the rocket when the headline is the
    # rocket) and the three facts: liftoff in the pad's time, the rocket, the visitor's view
    sub1 = '<span class="nd">Payload not disclosed</span>' if launch_pages.undisclosed(f["mis"]) else f'<span>{e(f["veh"])}</span>'
    # the line under the title (nexttab): the rocket and liftoff, here in the pad's zone; the script writes the visitor's own
    wt = when_text(when, f.get("tz") or "UTC")
    swap('<div class="hero-sub" id="heroSub"></div>', f'<div class="hero-sub" id="heroSub">{sub1}<span>{e(wt)}</span></div>')
    swap('<a class="hero-pg" id="heroPage" href="#launches" hidden>', f'<a class="hero-pg" id="heroPage" href="launch/{html.escape(str(f["id"]), quote=True)}/">')
    swap('<span id="ncName">Starlink</span>', f'<span id="ncName">{e(head)}</span>')
    # the provider's logo chip at the head of the hero (logoChip in app.js)
    swap('<span class="hlogo" id="heroLogo"><span class="lchip lchip-hero" style="--bc:#9FB4D6"><img class="plogo" src="providers/spacex.svg" width="184" height="23" alt="SpaceX"></span></span>',
         '<span class="hlogo" id="heroLogo">' + launch_pages.logo_chip(launch_pages.logo_of(f, providers, OTHERS), RATIOS, "hero", base="") + '</span>')
    # a live launch (applyLive in app.js): the LIVE badge, and the Watch button solid and first
    live = is_live(f, when, now)
    if live:
        m = max(1, round((now - when).total_seconds() / 60))
        swap('<span class="live-badge" id="heroLive" hidden><i aria-hidden="true"></i><span id="heroLiveT">Live now</span></span>',
             '<span class="live-badge" id="heroLive"><i aria-hidden="true"></i><span id="heroLiveT">'
             + ("Live now" if when >= now else f'Live now<span class="lv-ago"> · launched {m} min ago</span>') + '</span></span>')
        swap('<div class="hero-actions">', '<div class="hero-actions is-live">')
        # the flight panel (flyTick in app.js) is there from the first paint once the launch has left, with dashes, so it moves nothing
        if when <= now and f.get("v") in ("F9","FH","NG","VUL","SS","EL","SLS","NS","SUB","GEN") and f.get("st") != "tbd":
            swap('<div class="fly" id="fly" hidden aria-live="off">', '<div class="fly" id="fly" aria-live="off">')
            for i in ("flyH", "flyV", "flyD", "flyS", "flyE", "flyP"):
                swap(f'<dd id="{i}"></dd>', f'<dd id="{i}">&nbsp;</dd>')
    # outside the span where that stays true (a launch left the list, or the Watch button turned live) main is hidden until the script has
    # filled the hero in, as for a shared link, instead of showing this hero and then changing it
    if DL_HEAD in page:
        lo, hi = hero_window(feed, f, when, now)
        page = page.replace(DL_HEAD, '<script>if(/[?&]launch=/.test(location.search)||Date.now()<' + str(lo) + '||Date.now()>=' + str(hi)
                            + ')document.documentElement.className="dl"</script>', 1)
    # the one main button (heroWatch and updateRemind in app.js): the stream near liftoff and while live, else the reminder
    opts = watch_opts(f, providers)
    q = lambda x: html.escape(str(x), quote=True)
    if opts and live:
        main = opts[0]
        swap('id="heroWatch" href="https://www.youtube.com/@SpaceX/streams"', f'id="heroWatch" href="{q(main["url"])}"')
        swap('<span id="heroWatchT">Watch live</span></span><small class="w-src" id="heroWatchS">spacex.com</small>', f'<span id="heroWatchT">Watch live</span></span><small class="w-src" id="heroWatchS">{e(main["src"])}</small>')
    else:
        swap('id="heroWatch" href="https://www.youtube.com/@SpaceX/streams"', 'id="heroWatch" href="#" hidden')
        swap('<button class="btn btn-ghost" id="heroRemind" type="button">', '<button class="btn btn-solid" id="heroRemind" type="button">')
    return page


root = pathlib.Path(__file__).parent
zips_raw = (root / "data/zipdata.json").read_text(encoding="utf-8")
zips_packed = pack_zips(zips_raw)
t = (root / "src/template.html").read_text(encoding="utf-8")
# The official mark is the single source for both the nav icon and the favicon. The C2PA provenance <metadata> block is dead weight on the page, so drop it.
mark = re.sub(r"<metadata>.*?</metadata>", "", (root / "assets/astro-mark.svg").read_text(encoding="utf-8"), flags=re.S)
inner = re.search(r"<svg[^>]*>(.*)</svg>", mark, re.S).group(1)
for k in ("lg", "lo", "lm"):  # prefix ids so the inline symbol cannot collide with other defs on the page
    inner = inner.replace(f'id="{k}"', f'id="am-{k}"').replace(f"url(#{k})", f"url(#am-{k})")
symbol = '<symbol id="i-astro" viewBox="0 0 64 64">' + inner + "</symbol>"
# The live feed Worker (worker/README.md): data/config.json sets its URL, and a FEED_URL variable in the deploy overrides it. Empty means the page
# polls launches.json only. Only an https URL (or a local one, for testing) is accepted, since the page fetches it.
feed_url = (os.environ.get("FEED_URL") or json.loads((root / "data/config.json").read_text(encoding="utf-8")).get("feedUrl") or "").strip()
if feed_url and not re.fullmatch(r"https://[^\s\"'<>]+|http://(localhost|127\.0\.0\.1)(:\d+)?(/[^\s\"'<>]*)?", feed_url):
    print(f"ignoring feedUrl {feed_url!r}: it must be an https URL")
    feed_url = ""
# Sign in with an Astro account (auth.py, docs/SIGNIN-SETUP.md): off unless data/config.json or the deploy (AUTH=on) turns it on. Off, the
# build writes no /signin/ page, no account control and no new origin in any policy. A secret key or a bad URL stops the build.
import auth as _auth
try:
    AUTH = _auth.load(json.loads((root / "data/config.json").read_text(encoding="utf-8")))
except _auth.AuthConfigError as _err:
    raise SystemExit(f"sign in: {_err}")
print("sign in: " + (f"on, {AUTH['url']}" if AUTH else "off"))
# Launch alerts (alerts.py, docs/ALERTS-SETUP.md): off unless data/config.json or the deploy (ALERTS=on) turns them on. Off, the build writes
# no bell, no script and no new origin in any policy.
import alerts as _alerts
try:
    ALERTS = _alerts.ON = _alerts.load(json.loads((root / "data/config.json").read_text(encoding="utf-8")))
except _alerts.AlertsConfigError as _err:
    raise SystemExit(f"alerts: {_err}")
print("alerts: " + (f"on, {ALERTS['url']}" if ALERTS else "off"))
# Opt in sightings (sightings.py, docs/SIGHTINGS-SETUP.md): off unless data/config.json or the deploy (SIGHTINGS=on) turns them on
import sightings as _sight
try:
    SIGHT = _sight.ON = _sight.load(json.loads((root / "data/config.json").read_text(encoding="utf-8")))
except _sight.SightingsConfigError as _err:
    raise SystemExit(f"sightings: {_err}")
print("sightings: " + (f"on, {SIGHT['url']}" if SIGHT else "off"))
# Page counts (analytics.py, Phase 8 M1): Cloudflare Web Analytics, off unless data/config.json or the deploy (ANALYTICS=on, ANALYTICS_TOKEN) turns it on.
# Off, nothing is written. On, the beacon goes into every built page after they are all written (see below).
import analytics as _analytics
try:
    ANALYTICS = _analytics.ON = _analytics.load(json.loads((root / "data/config.json").read_text(encoding="utf-8")))
except _analytics.AnalyticsConfigError as _err:
    raise SystemExit(f"analytics: {_err}")
print("page counts: " + ("on" if ANALYTICS else "off"))
# The error log (errorlog.py, Phase 8 M2): the page reports its script errors to the Worker; off unless data/config.json or the deploy (ERRORS=on) turns it on.
import errorlog as _errorlog
try:
    ERRLOG = _errorlog.ON = _errorlog.load(json.loads((root / "data/config.json").read_text(encoding="utf-8")), (re.match(r"https?://[^/]+", feed_url).group(0) if feed_url else ""))
except _errorlog.ErrorsConfigError as _err:
    raise SystemExit(f"errors: {_err}")
print("error log: " + (f"on, {ERRLOG['url']}" if ERRLOG else "off"))
# Support Radar (support_page.py, Phase 8 M6): a quiet page under More, hidden until data/config.json (or SUPPORT_URL) has a payment link.
import support_page as _support
try:
    SUPPORT = _support.ON = _support.load(json.loads((root / "data/config.json").read_text(encoding="utf-8")))
except _support.SupportConfigError as _err:
    raise SystemExit(f"support: {_err}")
import launch_pages as _lp_support
_support.apply(_lp_support)
print("support page: " + ("on" if SUPPORT else "off (hidden until a payment link is set)"))
import corrections_page as _corr
_corr.apply(_lp_support)
# The deploy fetches the feed into dist/launches.json before building, and the page inlines it so it opens on live launches.
# Without that file (a plain local build) the page loads launches.json after it opens, or shows its sample data.
feed = "null"
feed_obj = None
try:
    feed_obj = json.loads((root / "dist/launches.json").read_text(encoding="utf-8"))
    # Phase 18 A4 (odd feeds): every page links /launch/<id>/, so an entry the launch pages cannot name (no mission and no rocket, no time,
    # an unsafe id) or a second entry with an id already seen is dropped here, once, for the main page and every page after it
    if isinstance(feed_obj, dict):
        import launch_pages as _lpf
        _seen = set()
        for _k in ("launches", "recent"):
            _keep = []
            for _f in feed_obj.get(_k) or []:
                if _lpf.has_page(_f) and _f["id"] not in _seen:
                    _seen.add(_f["id"])
                    _keep.append(_f)
            if isinstance(feed_obj.get(_k), list) and len(_keep) != len(feed_obj[_k]):
                print(f"feed: left out {len(feed_obj[_k]) - len(_keep)} {_k} entries with no name, no time, an unsafe id or a repeated id")
                feed_obj[_k] = _keep
                (root / "dist/launches.json").write_text(json.dumps(feed_obj, ensure_ascii=False), encoding="utf-8")  # the page fetches it again
    feed = json.dumps(feed_obj, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
except (OSError, ValueError):
    pass
now = datetime.now(timezone.utc)


def staticize(page, sky=True):
    """The page with the first launch written in; unchanged (the script fills the hero in as before) with no usable feed or a feed shape this
    does not know. Then the hero's text is the template's sample, which the script replaces after the first paint (it runs after it now),
    so main stays hidden until boot (class dl, as for a shared link) instead of moving: a no feed build is never the live site."""
    out = page
    if isinstance(feed_obj, dict) and feed_obj.get("generated"):
        try:
            out = hero_static(page, feed_obj, now, {p["key"]: p for p in json.loads((root / "data/providers.json").read_text(encoding="utf-8"))["providers"]})
        except (KeyError, TypeError, ValueError, AttributeError) as err:
            print(f"hero text left to the script: {err!r}")
    import skyevents_page
    out = out.replace("__SKYLINE__", skyevents_page.next_line(skyevents_page.load(), now) if sky else "")
    return out.replace(DL_HEAD, '<script>document.documentElement.className="dl"</script>', 1)

data_uri = lambda p: "data:image/" + ("webp" if p.suffix == ".webp" else "jpeg") + ";base64," + base64.b64encode(p.read_bytes()).decode()
# Provider logos (assets/providers/, white SVGs, see launch_pages.logo_of): copied next to the page and kept by the service worker; each
# provider's logo carries its width over height ("ar") so the page sizes it before it loads
PROVJ = json.loads((root / "data/providers.json").read_text(encoding="utf-8"))
OTHERS = PROVJ.get("others", [])
LOGOS = sorted(p.name for p in (root / "assets/providers").glob("*.svg"))
import launch_pages
RATIOS = {"providers/" + n: launch_pages.svg_ratio(root / "assets/providers" / n) for n in LOGOS}
(root / "dist/providers").mkdir(parents=True, exist_ok=True)
for n in LOGOS:
    shutil.copyfile(root / "assets/providers" / n, root / "dist/providers" / n)
# (the globe card and its WebGL world are gone: one planet, the hero's photograph; an old dist/ keeps no copy of them)
for _old in ("world.js",):
    if (root / "dist" / _old).exists():
        (root / "dist" / _old).unlink()
if (root / "dist/world").exists():
    shutil.rmtree(root / "dist/world")
# satellite.js (MIT, assets/vendor/, its licence beside it) for the ISS pass card: loaded by the page only in Nerd mode
if (root / "dist/vendor").exists():
    shutil.rmtree(root / "dist/vendor")
shutil.copytree(root / "assets/vendor", root / "dist/vendor")
# sign in: account.js (the header control, every page) and signin.js (/signin/); supabase.js is downloaded only once someone signs in
for _f in ("account.js", "signin.js"):
    if AUTH:
        # Sign in with Astro (auth mode "astro") has its own pair of scripts: an OpenID Connect client, no supabase.js
        shutil.copyfile(root / "src" / (_f.replace(".js", "_oidc.js") if AUTH.get("mode") == "astro" else _f), root / "dist" / _f)
    elif (root / "dist" / _f).exists():
        (root / "dist" / _f).unlink()
# launch alerts: alerts.js with the Worker's address, only when they are on
if ALERTS:
    (root / "dist/alerts.js").write_text((root / "src/alerts.js").read_text(encoding="utf-8").replace("__ALERTS_URL__", ALERTS["url"]), encoding="utf-8")
elif (root / "dist/alerts.js").exists():
    (root / "dist/alerts.js").unlink()
if not AUTH or AUTH.get("mode") == "astro":
    for _f in ("supabase.js", "supabase.LICENSE.txt"):
        if (root / "dist/vendor" / _f).exists():
            (root / "dist/vendor" / _f).unlink()
# The launch areas the launch pages show (assets/earth/areas/). The hero has no photo (design A, mission control, docs/LOOKUP.md);
# assets/earth/hero-wide-2560.webp stays in the repository for the share cards (launch_pages.share_image) and is not published
if (root / "dist/earth").exists():
    shutil.rmtree(root / "dist/earth")
shutil.copytree(root / "assets/earth/areas", root / "dist/earth/areas", ignore=shutil.ignore_patterns("*.md"))
if (root / "dist/planet").exists():  # an older build's planet (removed, noplanet)
    shutil.rmtree(root / "dist/planet")
if (root / "dist/loop").exists():
    shutil.rmtree(root / "dist/loop")
for p in PROVJ["providers"] + OTHERS:
    if p.get("logo"):
        p["ar"] = round(RATIOS[p["logo"]], 3)
# Space today (scripts/fetch_nasa.py writes data/nasa.json and its images in data/nasa/): inlined for the page, the images copied
# next to it. A section whose last good fetch is more than two days old is marked stale; with no data the page leaves the section out
NASA = None
if (root / "data/nasa.json").exists():
    try:
        NASA = json.loads((root / "data/nasa.json").read_text(encoding="utf-8"))
    except ValueError:
        NASA = None
if NASA:
    _bt = datetime.now(timezone.utc)
    for _k in ("epic", "sun", "apod", "neo"):
        _v = NASA.get(_k)
        if isinstance(_v, dict):
            try:
                if _bt - datetime.fromisoformat(str(_v.get("at")).replace("Z", "+00:00")) > timedelta(days=2):
                    _v["stale"] = True
            except ValueError:
                _v["stale"] = True
    if (root / "dist/nasa").exists():
        shutil.rmtree(root / "dist/nasa")
    if (root / "data/nasa").exists():
        shutil.copytree(root / "data/nasa", root / "dist/nasa")
NASA_JSON = json.dumps({k: v for k, v in (NASA or {}).items() if k != "missions"} or None, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
t = (t.replace("__NAVLINKS__", launch_pages.nav_links("next", main=True)).replace("__NAVMORE__", launch_pages.more_links("", main=True))
      .replace("__TABBAR__", launch_pages.tab_bar("next", main=True)).replace("__FLOWCSS__", launch_pages.FLOW_CSS).replace("__SEARCHBTN__", launch_pages.SEARCH_BTN + '<script src="/search.js" defer></script>')
      .replace("__FOOTNAV__", launch_pages.nav_links("", main=True)).replace("__FOOTMORE__", launch_pages.more_links("", main=True)))
t = (t.replace("__MARK__", symbol)
      .replace("__PROVIDERS__", json.dumps(PROVJ["providers"], separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/"))
      .replace("__PROVOTHERS__", json.dumps(OTHERS, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/"))
      .replace("__MODEL__", (root / "src/model.js").read_text(encoding="utf-8"))
      .replace("__APP__", (root / "src/app.js").read_text(encoding="utf-8"))
      .replace("__ZIP0__", json.dumps(zip_entry(zips_raw, "33130"), separators=(",", ":")))
      .replace("__FEEDURL__", json.dumps(feed_url))
      .replace("__NASA__", NASA_JSON)
      .replace("__FEED__", feed))  # last, so text inside the feed is never taken for a marker
# The calendar subscription (launches.ics, written with the launch pages): offered only when the build has live launches to put in it
_has_feed = isinstance(feed_obj, dict) and bool(feed_obj.get("generated")) and bool(feed_obj.get("launches"))
t = (t.replace("<!--CALSUB-->", '      <p class="note cal-sub"><span>Every upcoming launch in your calendar, with alerts a day before and 30 minutes before. '
               'Times update as launches move.</span><a href="webcal://astroradar.io/launches.ics">Subscribe to calendar</a>'
               '<span>or add <a href="https://astroradar.io/launches.ics">astroradar.io/launches.ics</a> by URL</span></p>\n'
               # how to subscribe, closed until asked for (iPhone: the webcal link opens Calendar; Google: only from a computer, by URL)
               '      <p class="note cal-how">On an iPhone or iPad, tap Subscribe to calendar, then Subscribe, '
               'then Add. In Google Calendar, on a computer, choose the plus beside Other calendars, then From URL, and paste '
               'https://astroradar.io/launches.ics. Google refreshes a subscribed calendar on its own schedule, so a moved launch can take several '
               'hours to show there; each launch\'s page here is always current.</p>' if _has_feed else "")
      .replace("<!--CALUP-->", '<details class="hn-cal"><summary>Subscribe to calendar</summary><p>Every upcoming launch in your calendar, with alerts a day before and 30 minutes before. '
               'Times update as launches move; Google can take hours to show a change.</p>'
               '<p><a href="webcal://astroradar.io/launches.ics">Subscribe on iPhone or iPad</a></p>'
               '<p>Google Calendar, on a computer: Other calendars, the plus, From URL, and paste https://astroradar.io/launches.ics.</p></details>' if _has_feed else "")
      .replace("<!--CALFOOT-->", ('        <a href="webcal://astroradar.io/launches.ics">Launch calendar</a>\n' if _has_feed else "") + '        <a href="/feed/">Feeds</a>\n' + '        ' + launch_pages.BROKE + '\n'))
# The page body has no document wrapper (it is also published as a hosted artifact), so add one for standalone hosting.
# the favicon sits on the page color tile (the PNG icons do too), so the white A still shows on a light browser tab
fav = "data:image/svg+xml," + urllib.parse.quote(re.sub(r"(<svg[^>]*>)", r'\1<rect width="64" height="64" rx="14" fill="#04050C"/>', mark, count=1))
# Metadata for search and link previews. The share image (1200 by 630) and the PNG icons in assets/ were rendered in headless
# Chrome from earth.jpg and astro-mark.svg, so render them again if either changes.
SITE = "https://astroradar.io/"
TITLE = "Astro Radar · Every rocket launch, checked against your sky"
DESC = ("Every rocket launch in the next 30 days from SpaceX, NASA, Blue Origin, Rocket Lab and every other major provider, "
        "with the official stream and whether you can see it from your ZIP code.")
META = "".join(f'<meta {k}="{n}" content="{v}">\n' for k, n, v in (
    ("name", "description", DESC),
    ("property", "og:type", "website"), ("property", "og:site_name", "Astro Radar"), ("property", "og:url", SITE),
    ("property", "og:title", TITLE), ("property", "og:description", DESC),
    ("property", "og:image", SITE + "og-image.jpg"), ("property", "og:image:width", "1200"), ("property", "og:image:height", "630"),
    ("property", "og:image:alt", "Astro Radar over a night view of Earth from orbit"),
    ("name", "twitter:card", "summary_large_image"), ("name", "twitter:title", TITLE), ("name", "twitter:description", DESC),
    ("name", "twitter:image", SITE + "og-image.jpg")))
# Installable: the web app manifest and the iPhone home screen tags (app.js registers the service worker once the page has loaded)
APP_HEAD = ('<link rel="manifest" href="manifest.webmanifest">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
            '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
            '<meta name="apple-mobile-web-app-title" content="Radar">\n')
# The upcoming launches for search engines: an ItemList of Events (the next ten not yet flying), each pointing at its launch page and its
# share card (the site's image when the build cannot draw cards, without Pillow)
import importlib.util
_card = importlib.util.find_spec("PIL") is not None
LD_MAIN = ""
if isinstance(feed_obj, dict):
    _items = []
    # the change log (scripts/changelog.py) next to the feed, for the same rescheduled rule as the launch pages (launch_pages.event_status)
    try:
        _chg = json.loads((root / "dist/changes.json").read_text(encoding="utf-8")).get("launches") or {}
    except (OSError, ValueError, AttributeError):
        _chg = {}
    for _L in feed_obj.get("launches") or []:
        if len(_items) >= 10:
            break
        if (not isinstance(_L, dict) or _L.get("st") == "flight" or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(_L.get("id") or ""))
                or not _L.get("mis") or not _L.get("utc")):
            continue
        _pad = _L.get("pad") or {}
        _st, _prev = launch_pages.event_status(_chg.get(_L["id"]))
        _items.append({"@type": "ListItem", "position": len(_items) + 1, "item": {
            "@type": "Event", "name": launch_pages.page_title(_L), "startDate": _L["utc"],
            "url": SITE + "launch/" + _L["id"] + "/", "eventStatus": _st, **({"previousStartDate": _prev} if _prev else {}),
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "image": SITE + ("launch/" + _L["id"] + "/share.jpg" if _card else "og-image.jpg"),
            "location": {"@type": "Place", "name": _pad.get("n") or "Launch site", "address": _pad.get("full") or _pad.get("n") or "Launch site"}}})
    if _items:
        LD_MAIN = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Upcoming rocket launches",
                   "itemListElement": _items}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n")
PREFIX = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="theme-color" content="#04050C">\n'
          '<title>' + TITLE + '</title>\n' + META + '<link rel="canonical" href="' + SITE + '">\n' + __import__("feeds_page").feeds_head() +
          '<link rel="icon" href="' + fav + '" type="image/svg+xml">\n<link rel="icon" href="favicon-32.png" type="image/png" sizes="32x32">\n'
          '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="preconnect" href="https://api.weather.gov" crossorigin>\n' + APP_HEAD + DL_HEAD + BOOT_WATCH + TAB_HEAD +'\n'
          + LD_MAIN + '</head>\n<body>\n')
(root / "dist").mkdir(exist_ok=True)
for f in ("og-image.jpg", "apple-touch-icon.png", "favicon-32.png",
          "icon-192.png", "icon-512.png", "icon-maskable-512.png"):
    shutil.copyfile(root / "assets" / f, root / "dist" / f)
# The ZIP table is its own file (about 860 KB packed); the page fetches it after it has painted. The artifact keeps it inline.
(root / "dist/zips.json").write_text(zips_packed, encoding="utf-8")
(root / "dist/fonts").mkdir(exist_ok=True)
for _, _, f in FONTS:
    shutil.copyfile(root / "assets/fonts" / (f + ".woff2"), root / "dist/fonts" / (f + ".woff2"))
out = root / "dist/index.html"
# the page's own <title> moves into the head above; the artifact keeps it where it is


def with_account(page):
    """the main page with the account control at the end of its header bar, its style and its script (sign in on only; never the artifact)"""
    if not AUTH:
        return page
    end = '</a>\n    </div>\n  </div>\n</header>'
    assert page.count(end) == 1, "the header's end was not found for the account control"
    page = page.replace(end, '</a>\n      ' + _auth.slot(AUTH) + '\n    </div>\n  </div>\n</header>\n<script src="account.js" defer></script>', 1)
    # (the Astro tab, whose "no accounts" line this changed, is gone: Watch with friends is the Astro page, which says so itself)
    return page.replace("</style>", _auth.CSS + "</style>", 1)


def with_alerts(page):
    """the main page with Get alerts beside Launch details in the hero (app.js fills in the launch on show), its style (alerts on only)"""
    if not ALERTS:
        return page
    a = '<a class="hero-pg" id="heroPage" href="#launches" hidden>Launch details</a>'
    assert page.count(a) == 1, "the hero's Launch details link was not found for the alerts bell"
    page = page.replace(a, a + '\n      <button class="hero-pg al-bell" id="heroBell" type="button" aria-haspopup="dialog" hidden><span class="al-t">Get alerts</span></button>', 1)
    return page.replace("</style>", _alerts.CSS + "</style>", 1)


out.write_text(css_bare(staticize(PREFIX + with_alerts(with_account(re.sub(r"<title>.*?</title>\n?", "", t, count=1).replace("__ZIPTAG__", "").replace("__FONTLINKS__", FONT_LINKS).replace("__FONTFACE__", FONT_FACE))) + "\n</body>\n</html>\n")), encoding="utf-8")
# the artifact has no files beside it, so it carries the provider logos inline
_art = staticize(t
                 .replace("__ZIPTAG__", '<script type="application/json" id="zipdata">' + zips_packed + "</script>")
                 .replace("__FONTLINKS__", ART_FONTS).replace("__FONTFACE__", ""))
for n in LOGOS:
    _art = _art.replace('"providers/' + n + '"', '"data:image/svg+xml;base64,' + base64.b64encode((root / "assets/providers" / n).read_bytes()).decode() + '"')
_art = re.sub(r'(<script type="application/json" id="nasadata">).*?(</script>)', r'\1null\2', _art, count=1, flags=re.S)
(root / "dist/artifact.html").write_text(css_bare(_art), encoding="utf-8")
# The page's script (model.js and app.js) is a file of its own, not inline: the HTML was 114 KB gzipped with it, and on a slow phone
# line every byte of it came before the first paint. It is named by a hash of its content so a new deploy never meets an old copy in a
# cache, and kept by the service worker. The artifact keeps it inline, since it has no files beside it.
# The countdown's digits are filled in before the script arrives from
# the inlined feed (COUNT_JS, the same rule as the hero's launch: the first one not gone more than 15 minutes), so they never show 00.
COUNT_JS = ('<script>(function(){try{var f=JSON.parse(document.getElementById("feeddata").textContent),n=Date.now(),L=((f&&f.launches)||[]).filter(function(l){return Date.parse(l.utc)>n-9e5})[0];'
            'if(!L)return;var s=Math.max(0,Math.round((Date.parse(L.utc)-n)/1e3)),p=function(v){return(v<10?"0":"")+v};'
            '[["cD",Math.min(99,Math.floor(s/86400))],["cH",Math.floor(s%86400/3600)],["cM",Math.floor(s%3600/60)],["cS",s%60]].forEach(function(x){var e=document.getElementById(x[0]);if(e)e.textContent=p(x[1])});'
            'var c=document.querySelector(".count");if(c)c.classList.toggle("nod",s<86400)}catch(e){}})()</script>')
LOADER_JS = '<script src="__APPJS__" defer></script>'
_page = out.read_text(encoding="utf-8")
_m = list(re.finditer(r"<script>\n(.*?)\n</script>\n<script>\n(.*?)\n</script>", _page, re.S))
assert len(_m) == 1, "the model and app scripts were not found at the end of the page"
_js = _m[0].group(1) + "\n;\n" + _m[0].group(2) + "\n"
APPJS = "app-" + __import__("hashlib").sha256(_js.encode("utf-8")).hexdigest()[:10] + ".js"
for _old in (root / "dist").glob("app-*.js"):
    _old.unlink()
(root / "dist" / APPJS).write_text(_js, encoding="utf-8")
out.write_text(_page[:_m[0].start()] + (COUNT_JS if '"launches"' in _page else '') + LOADER_JS.replace("__APPJS__", APPJS) + _page[_m[0].end():], encoding="utf-8")
# A content security policy for the built page: scripts only from this site or the exact inline scripts the build wrote (their hashes, so
# a changed or injected script does not run); data only from this site, the National Weather Service and the live feed Worker. Inline
# styles stay allowed (the page and its script set style attributes). The artifact has none, since its host sets its own.
import hashlib as _hl
def csp_for(page, connect):
    hashes = ["'sha256-" + base64.b64encode(_hl.sha256(s.encode("utf-8")).digest()).decode() + "'"
              for s in re.findall(r"<script>(.*?)</script>", page, re.S)]
    return ("default-src 'self'; script-src 'self' " + " ".join(hashes) + "; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
            "font-src 'self'; connect-src 'self' " + " ".join(connect) + "; worker-src 'self'; manifest-src 'self'; media-src 'self'; "
            "object-src 'none'; base-uri 'self'; form-action 'self'")
CONNECT = ["https://api.weather.gov", "https://ll.thespacedevs.com"] + ([re.match(r"https?://[^/]+", feed_url).group(0)] if feed_url else [])
if ALERTS and ALERTS["origin"] not in CONNECT:
    CONNECT.append(ALERTS["origin"])
_page = out.read_text(encoding="utf-8")
out.write_text(_page.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="' + csp_for(_page, CONNECT) + '">\n', 1), encoding="utf-8")
print(f"built {out} ({out.stat().st_size:,} bytes)")
# A page for every launch in the inlined feed (launch_pages.py), with the sitemap, robots.txt, the 404 page and the calendar feed.
# A plain local build has no feed: the shared files are still written, with no launch pages and an empty calendar.
import launch_pages
_feed = feed_obj if isinstance(feed_obj, dict) and feed_obj.get("generated") else {"launches": [], "recent": []}
launch_pages.NASA_PHOTOS = (NASA or {}).get("missions") or {}
# The live feed in the browser, for when no feed Worker is set (FEED_URL empty) and the deploy's launches.json has aged (the scheduled
# deploy runs hours late): worker/src/feed.js, the Worker's port of scripts/fetch_launches.py, unchanged, wrapped as a plain script that
# app.js loads only then (window.LL2). providers.json goes in where the module imports it.
_fj = (root / "worker/src/feed.js").read_text(encoding="utf-8")
_imp = "import providersFile from '../../data/providers.json' with { type: 'json' };"
assert _imp in _fj, "worker/src/feed.js no longer imports providers.json as build.py expects"
_fj = _fj.replace(_imp, "const providersFile = " + (root / "data/providers.json").read_text(encoding="utf-8").strip() + ";")
_fj = re.sub(r"^export (const|function|async function) ", r"\1 ", _fj, flags=re.M)
assert "export " not in re.sub(r"//.*", "", _fj), "feed.js has an export build.py does not unwrap"
(root / "dist").mkdir(exist_ok=True)
(root / "dist/ll2.js").write_text("/* Astro Radar: Launch Library 2 to the site's feed in the browser (worker/src/feed.js, wrapped by build.py) */\n(function () {\n"
                                  + _fj + "\nwindow.LL2 = { buildFeed: buildFeed, upstreamUrl: upstreamUrl };\n})();\n", encoding="utf-8")
_made, _big = launch_pages.build_pages(root / "dist", _feed, {p["key"]: p for p in json.loads((root / "data/providers.json").read_text(encoding="utf-8"))["providers"]},
                                       now, {"watch_opts": watch_opts, "is_live": is_live, "when_text": when_text, "others": OTHERS, "ratios": RATIOS, "auth": AUTH, "sightings": SIGHT},
                                       (root / "src/model.js").read_text(encoding="utf-8"), mark,
                                       {"manifest": '<link rel="manifest" href="/manifest.webmanifest">\n',
                                        "csp": '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\'; style-src \'self\'; '
                                               'img-src \'self\'; font-src \'self\'; connect-src \'self\'; manifest-src \'self\'; object-src \'none\'; base-uri \'self\'">\n'})
print(f"launch pages: {len(_made)} (largest {_big:,} bytes)")

# The Spanish site (/es/, es_site.py, docs/ESPANOL.md): a Spanish twin of every page, written from the English pages above with the words
# in data/es.json; each page links its twin both ways (hreflang) and the sitemap lists both
import es_site
_es_missing = es_site.build(root / "dist")
# thin pages (Phase 16 A1, docs/PAGE_AUDIT.md): noindex, out of the sitemap and the hreflang pairs, still linked and still in the site's own search
import prune_pages
_pr = prune_pages.apply(root / "dist")
print(f"prune: {len(_pr['en'])} English pages and {len(_pr['es'])} Spanish twins noindex, {_pr['ics']} calendar files out of the sitemap")
import search_site
print("search index: %d English entries, %d Spanish" % search_site.write_index(root / "dist"))

# alerts on: every page with a bell (English and Spanish) loads alerts.js and may reach the alert Worker
if ALERTS:
    _n = 0
    for _h in (root / "dist").rglob("*.html"):
        if _h.name == "artifact.html":
            continue
        _t = _h.read_text(encoding="utf-8")
        _u = _alerts.page_bits(_t)
        if _u != _t:
            _h.write_text(_u, encoding="utf-8")
            _n += 1
    print(f"alerts: {_n} pages have a bell")

# sign in on: every page's policy lets it talk to Astro's auth server (the header control reads the signed in user's own profile)
if AUTH:
    _n = 0
    for _h in (root / "dist").rglob("*.html"):
        if _h.name == "artifact.html":
            continue
        _t = _h.read_text(encoding="utf-8")
        _c = re.search(r"connect-src [^;\"]*", _t)
        if not _c or AUTH["origin"] in _c.group(0).split():
            continue
        _u = _t.replace(_c.group(0), _c.group(0) + " " + AUTH["origin"], 1)
        if _u != _t:
            _h.write_text(_u, encoding="utf-8")
            _n += 1
    print(f"sign in: {_n} more pages may reach {AUTH['origin']}")

# The effects (docs/FX.md): fxb.js and fxb.css (F1 to F5) are fetched after load on every page since Phase 21; fx.js and fx.css (F6 to F13) only
# in a browser that turned the preview on (?fx=1). data/config.json "fx": {"on": true} (or FX=on in the deploy) makes the preview the default
# for every visitor: data-fxon on every page's <html>.
FXON = os.environ.get("FX") == "on" or bool((json.loads((root / "data/config.json").read_text(encoding="utf-8")).get("fx") or {}).get("on"))
if FXON:
    _n = 0
    for _h in (root / "dist").rglob("*.html"):
        _t = _h.read_text(encoding="utf-8")
        if _h.name != "artifact.html" and "<html" in _t and "data-fxon" not in _t:
            _h.write_text(_t.replace("<html", "<html data-fxon", 1), encoding="utf-8")
            _n += 1
    print(f"effects: on by default on {_n} pages")

if ANALYTICS:  # the beacon on every page, English and Spanish, before the service worker hashes them
    print(f"page counts: the beacon is on {_analytics.inject(root / 'dist', ANALYTICS['token'])} pages")
if ERRLOG:  # the reporting script on every page, English and Spanish, before the service worker hashes them
    (root / "dist/errors.js").write_text(_errorlog.script(root, ERRLOG["url"]), encoding="utf-8")
    print(f"error log: the script is on {_errorlog.inject(root / 'dist', ERRLOG['origin'])} pages")

# The web app manifest (add to home screen on iPhone and Android) and the service worker (src/sw.js). The worker keeps the shell, the
# hero photo and the last good launches.json for offline use; its version is a hash of everything it keeps plus the page, so every
# deploy installs a new worker and drops the old shell.
import hashlib
(root / "dist/manifest.webmanifest").write_text(json.dumps({
    "name": "Astro Radar", "short_name": "Radar", "description": DESC, "id": "/", "start_url": "/", "scope": "/",
    "display": "standalone", "background_color": "#04050C", "theme_color": "#04050C", "lang": "en", "categories": ["news", "weather", "education"],
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=1) + "\n", encoding="utf-8")
SHELL = (["manifest.webmanifest", "favicon-32.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png"] + ["icons/" + k + ".svg" for k in launch_pages.TAB_ICONS] + ["offline.html"]
         + [f"fonts/{f}.woff2" for _, _, f in FONTS] + ["providers/" + n for n in LOGOS] + [APPJS, "astro/", "about/", "privacy/", "data/", "live/", "live/world-960.webp", "news/", "logbook/", "logcore.js", "logbook.js", "guide/", "live.js", "news.js", "model.js", "moon.js", "launch.css", "launch.js", "lookup.js", "night.js", "tonight.js", "wallpaper.js", "mycard.js", "trip.js", "going.js", "night.css", "mark.svg", "es/", "es.js"]
         + (["nasa/epic-640.jpg"] if (root / "dist/nasa/epic-640.jpg").exists() else []))
_lh = hashlib.sha256()
for f in sorted(x for x in (root / "assets/earth/areas").rglob("*.*") if x.suffix != ".md") + sorted((root / "dist/earth").glob("*.*")) + sorted((root / "dist/planet").glob("*.*")):
    _lh.update(f.read_bytes())
_h = hashlib.sha256()
for f in ["index.html"] + SHELL:
    _h.update((root / "dist" / (f + "index.html" if f.endswith("/") else f)).read_bytes())
_sw = (root / "src/sw.js").read_text(encoding="utf-8").replace("__VERSION__", _h.hexdigest()[:12]).replace("__SHELL__", json.dumps(SHELL)).replace("__LOOPV__", _lh.hexdigest()[:12])
(root / "dist/sw.js").write_text(_sw, encoding="utf-8")
print(f"service worker version {_h.hexdigest()[:12]}, {len(SHELL) + 1} files kept")
