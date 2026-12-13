"""Astro Academy (/academy/, and /es/academy/ from es_site.py): how rockets and launches work, in plain words, for curious adults and teens.
Phase 2 part 1: the home (the five topics, the next real launch to watch) and the glossary. The lessons are added topic by topic (ops/QUEUE.md,
docs/ACADEMY.md); a topic without lessons says so instead of linking nowhere. Rules for everything here: ops/ACADEMY-RULES.md. Facts only from NASA, ESA
or the provider's own pages, each with the day it was checked (SOURCES); our own words; nothing that looks live that is not."""
import html
from datetime import datetime

SITE = "https://astroradar.io/"
CHECKED = "December 11, 2026"

# the five topics; lessons: (slug, title) once a topic has them (the slug is the page /academy/<slug>/)
TOPICS = (
    ("launch", "How a launch works", "The countdown, Max Q, staging, landing a booster and reaching orbit.", "LESSONS"),
    ("apollo", "Apollo and the Moon", "How people first went to the Moon, and what it took.", "APOLLO"),
    ("today", "Rockets of today", "The rockets flying now, and what makes each one different.", "ROCKETS"),
    ("basics", "Space basics", "Orbits, gravity and why space is so hard to reach.", "BASICS"),
    ("stars", "Stars and the universe", "What stars are, and what is out beyond the Sun.", "STARS"),
    ("howrockets", "How rockets work and are built", "Thrust, engines, fuels, stages, steering, and how a rocket is built and tested.", "HOWROCKETS"),
    ("history", "History of rockets", "From fire arrows to Starship: the famous rockets, and how big each one was.", "HISTORY"),
    ("spacex", "How SpaceX changed the game", "From landing boosters to catching them: reuse, cost, pace and Starship.", "SPACEX"),
    ("mars", "Mars and beyond", "Rovers, landings, a trip with people, and the icy moons of the outer planets.", "MARS"),
    ("scopes", "Telescopes", "Hubble, Webb, how far light shows the past, the early universe, and telescopes for other kinds of light.", "SCOPES"),
    ("careers", "Space careers", "Astronauts, engineers, flight controllers and how a student can start, in NASA's and ESA's own words.", "CAREERS"),
    ("watch", "Watch a launch like a pro", "What to bring, photographing a launch, reading the countdown, sound and safety.", "WATCH"),
)

# the glossary: (id, term, one line meaning, ids of terms it relates to). Every meaning is one plain sentence in our own words, checked against
# the sources below. A term is anchored by its id, so a lesson or a launch page can link /academy/#max-q.
TERMS = (
    ("abort", "Launch abort system", "A rocket on the crew capsule that pulls the astronauts clear if the launch goes wrong; if all goes well it is dropped after the early climb.", ("staging",)),
    ("apogee-perigee", "Apogee and perigee", "Perigee is the point of an orbit closest to the Earth; apogee is the farthest.", ("orbit",)),
    ("booster", "Booster", "The first stage of the rocket, which drops away once its fuel is spent.", ("staging", "upper-stage")),
    ("fairing", "Fairing", "The nose shell that shields the spacecraft during the climb, then splits in two and falls away.", ("staging",)),
    ("geo", "Geostationary orbit", "An orbit about 35,786 km up where a satellite circles the Earth once a day, staying above the same spot on the equator.", ("gto",)),
    ("go-no-go", "Go or no go poll", "A final check where each member of the launch team says go or no go before the countdown continues.", ("hold",)),
    ("seco", "SECO", "Second engine cutoff: the upper stage's engine shuts off after a burn; there can be more than one burn.", ("meco",)),
    ("upper-stage", "Upper stage", "The stage that takes over after the first drops away and carries the payload the rest of the way to orbit.", ("booster", "seco")),
    ("drone-ship", "Drone ship", "A robotic barge at sea where a booster can land.", ("rtls",)),
    ("gto", "Geostationary transfer orbit (GTO)", "An egg shaped orbit that reaches up toward 35,786 km, where a satellite can then settle over one spot on the equator.", ("leo",)),
    ("hold", "Hold", "A planned or unplanned pause in the countdown; the clock restarts when the team is ready.", ("scrub", "t-minus")),
    ("iss", "International Space Station (ISS)", "A crewed science lab in low Earth orbit that circles the Earth about every 90 minutes.", ("leo",)),
    ("launch-window", "Launch window", "The stretch of time in which a rocket can lift off and still reach its target.", ("hold",)),
    ("leo", "Low Earth orbit (LEO)", "An orbit less than about 2,000 km above the Earth; the space station is here.", ("orbit",)),
    ("look-up", "Look Up", "Astro Radar's own estimate of whether you can see a launch from your ZIP code; a model, not a promise.", ("twilight-jellyfish",)),
    ("max-q", "Max Q", "The moment the air pushes hardest on the rocket; after it the air thins faster than the rocket speeds up.", ("staging",)),
    ("meco", "MECO", "Main engine cutoff: the first stage's main engines shut down, just before it separates.", ("staging",)),
    ("orbit", "Orbit", "Falling around the Earth: the sideways speed is so high (about 28,000 km/h in low orbit) that the ground curves away as fast as you fall.", ("leo",)),
    ("polar-orbit", "Polar orbit", "An orbit that goes roughly from pole to pole, usually low.", ("leo",)),
    ("rtls", "RTLS", "Return to launch site: the booster flies back and lands on land near where it launched.", ("drone-ship",)),
    ("scrub", "Scrub", "Calling off a scheduled launch attempt, so it can try again later.", ("hold",)),
    ("sound-delay", "Sound delay", "Sound travels about 340 metres per second, so the roar of a launch reaches you seconds after you see liftoff, longer the farther away you are.", ()),
    ("staging", "Staging", "Letting go of a used stage so the rest of the rocket is lighter.", ("meco", "max-q")),
    ("t-minus", "T minus", "The countdown to liftoff; its clock pauses during holds.", ("hold",)),
    ("twilight-jellyfish", "Twilight jellyfish", "A glowing cloud you can see near sunrise or sunset when a rocket's plume climbs into sunlight above a sky that is still dark.", ("look-up",)),
)

# where each definition was checked (NASA or ESA, or the provider's own page), with the day: filled from the check in docs/ACADEMY.md
SOURCES = (
    ("NASA Glenn: Dynamic pressure (Max Q)", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/dynamic-pressure-2/"),
    ("NASA: the Artemis II launch countdown (T minus, holds, launch window)", "https://www.nasa.gov/general/nasa-releases-artemis-ii-moon-mission-launch-countdown/"),
    ("NASA Commercial Crew: Main Engine Cutoff, Falcon 9's first stage separates (MECO, staging, drone ship)", "https://blogs.nasa.gov/commercialcrew/2021/11/10/main-engine-cutoff-falcon-9s-first-stage-separates/"),
    ("NASA Commercial Crew: first stage main engine cutoff and the booster's return (RTLS)", "https://www.nasa.gov/blogs/commercialcrew/2025/08/01/first-stage-main-engine-cutoff-first-second-stages-separate-4"),
    ("NASA: Dictionary of Technical Terms for Aerospace Use, S (scrub)", "https://er.jsc.nasa.gov/seh/s.html"),
    ("SpaceX: the Transporter-18 mission timeline (SECO, the second stage's engine cutoff)", "https://www.spacex.com/launches/transporter18"),
    ("NASA: Materials for Launch Vehicle Structures (booster, fairing)", "https://ntrs.nasa.gov/citations/20170001809"),
    ("NASA: Basics of Spaceflight glossary (apogee, perigee)", "https://science.nasa.gov/learn/basics-of-space-flight/glossary/"),
    ("NASA: Rockets Educator Guide (stages)", "https://www.nasa.gov/wp-content/uploads/2012/07/rockets-educator-guide-20.pdf"),
    ("NASA: Ensuring astronaut safety, Orion launch abort system", "https://www.nasa.gov/wp-content/uploads/2015/04/orion_las_fact_sheet_8.5x11_4page_11_19_15.pdf"),
    ("NASA: Artemis II launch day updates (the go or no go poll)", "https://www.nasa.gov/blogs/missions/2026/04/01/live-artemis-ii-launch-day-updates/"),
    ("ESA: Types of orbits (LEO, GTO, geostationary, polar)", "https://www.esa.int/Our_Activities/Space_Transportation/Types_of_orbits"),
    ("NASA: What is an orbit?", "https://spaceplace.nasa.gov/orbits/en/"),
    ("NASA: International Space Station facts and figures", "https://www.nasa.gov/international-space-station/space-station-facts-and-figures/"),
    ("NASA APOD: Launch Plume, SpaceX Jellyfish (the twilight effect)", "https://science.nasa.gov/image-article/apod-2026-march-19-launch-plume-spacex-jellyfish/"),
    ("NASA Glenn: Speed of sound", "https://www.grc.nasa.gov/www/k-12/BGP/sound.html"),
)

CSS = """
.thisday{margin:12px 0 0;max-width:68ch;font-size:var(--t-s,14px);color:var(--fg-2)}.thisday b{color:var(--fg);font-weight:600}.thisday a{color:var(--fg-2);text-decoration:underline}
.gl{margin:16px 0 0;display:grid;gap:0 var(--s6)}
.gl>div{padding:14px 0;border-top:1px solid var(--line-c)}
.gl dt{font-weight:600;font-size:16px;color:var(--fg)}
.gl dd{margin:4px 0 0;font-size:16px;color:var(--fg-2);max-width:68ch}
.gl .rel{display:block;margin-top:6px;font-size:14px;color:var(--fg-3)}
.gl .rel a{position:relative}
.gl .rel a::after{content:"";position:absolute;left:-4px;right:-4px;top:50%;height:44px;transform:translateY(-50%)}
@media (min-width:1100px){.gl{grid-template-columns:1fr 1fr}}
.ac-soon{flex:none;font-size:14px;color:var(--fg-3)}
.ul .ac-ls{flex:1 0 100%;display:grid;gap:0;margin:6px 0 0;padding:0;list-style:none;counter-reset:l}
.ul .ac-ls li{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:44px;padding:0;border-radius:0;background:none;box-shadow:none;counter-increment:l}
.ul .ac-ls li>a{flex:1;font-weight:500;color:var(--fg)}
.ul .ac-ls li>a::before{content:counter(l) "  ";color:var(--fg-3)}
.ac-ok{font-size:14px;color:var(--go)}
"""


def _term(i):
    return next(t for t in TERMS if t[0] == i)


def glossary():
    e = html.escape
    rows = []
    for tid, term, meaning, rel in sorted(TERMS, key=lambda t: t[1].lower()):
        r = ""
        if rel:
            r = '<span class="rel">See also: ' + ", ".join(f'<a href="#{e(x)}">{e(_term(x)[1])}</a>' for x in rel) + "</span>"
        rows.append(f'<div id="{e(tid)}"><dt>{e(term)}</dt><dd>{e(meaning)}{r}</dd></div>')
    return '<dl class="gl">' + "".join(rows) + "</dl>"


def topics():
    e = html.escape
    rows = []
    import academy_lessons
    for slug, title, blurb, lessons in TOPICS:
        if lessons in ("LESSONS", "APOLLO", "ROCKETS", "BASICS", "STARS", "HOWROCKETS", "HISTORY", "SPACEX", "MARS", "SCOPES", "CAREERS", "WATCH"):
            ls = getattr(academy_lessons, lessons)
            end = f'<a class="q" href="/academy/{e(ls[0]["slug"])}/">{academy_lessons.UI["start"]}</a>'
            more = ('<ol class="ac-ls">' + "".join(f'<li><a href="/academy/{e(l["slug"])}/">{e(l["title"])}</a><span class="ac-ok" data-slug="{e(l["slug"])}" hidden>{academy_lessons.UI["ok"]}</span></li>' for l in ls) + "</ol>")
        else:
            end = '<span class="ac-soon">Lessons coming soon</span>'
            more = ""
        rows.append(f'<li><span class="t"><b>{e(title)}</b><span>{e(blurb)}</span></span>{end}{more}</li>')
    return '<ul class="ul">' + "".join(rows) + "</ul>"


def next_launch(feed, ctx):
    """the next real launch to watch: the first upcoming one in the feed (the lessons end here), written at build time"""
    e = html.escape
    now = ctx["now"]
    for f in (feed or {}).get("launches") or []:
        try:
            when = datetime.fromisoformat(str(f["utc"]).replace("Z", "+00:00"))
        except (KeyError, TypeError, ValueError):
            continue
        if not (f.get("id") and f.get("mis") and f.get("veh")) or f.get("st") == "flight" or when <= now:
            continue
        utc_txt, _ = ctx["when_lines"](when, f.get("tz"), ctx["when_text"])
        pad = (f.get("pad") or {}).get("n") or "Pad not announced yet"
        tbd = ", time to be confirmed" if f.get("st") == "tbd" else ""
        return ('<ul class="ul"><li><span class="t"><a href="/launch/' + e(f["id"]) + '/">' + e(ctx["short_name"](f.get("mis"), f.get("veh"))) + "</a>"
                f'<span>{e(f["veh"])} · {e(pad)}{tbd}</span>'
                f'<span><time datetime="{when.strftime("%Y-%m-%dT%H:%M:%SZ")}" data-local>{e(utc_txt)}</time></span></span>'
                '<a class="q" href="/#launches">All launches</a></li></ul>')
    return ""


def body(ctx, feed):
    nxt = next_launch(feed, ctx)
    src = ""
    if SOURCES:
        src = ("<details class=\"fold\">\n<summary><h2>Sources</h2></summary>\n<p>Each meaning is written in our own words and checked against these pages on "
               + CHECKED + ".</p><ul class=\"nl\">" + "".join(f'<li><a href="{html.escape(u)}" lang="en" target="_blank" rel="noopener">{html.escape(t)}</a></li>' for t, u in SOURCES)
               + "</ul></details>\n")
    return ("<p class=\"sub\">How rockets and launches work, in plain words. Pick a topic, or look up a word you just heard on a webcast.</p>\n"
            "<p class=\"thisday\" id=\"thisDay\" hidden></p>\n"
            "<h2>Topics</h2>\n" + topics() + "\n"
            + ("<h2>Next real launch to watch</h2>\n<p>See what you just learned on a real launch.</p>\n" + nxt + "\n" if nxt else "")
            + "<h2>Glossary</h2>\n<p>The words you hear at a launch, in one line each.</p>\n" + glossary() + "\n" + src)


def write_all(dist, ctx, page, feed=None):
    """Writes /academy/; returns its URL for the sitemap"""
    out = dist / "academy"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(
        page("academy", "Astro Academy",
             "How rockets and launches work in plain words: the topics, a glossary of launch words (Max Q, MECO, scrub, RTLS) and the next real launch to watch.",
             body(ctx, feed), ctx, here="academy", head='<script src="/academy.js" defer></script>\n<script src="/thisday.js" defer></script>\n', script=True), encoding="utf-8")
    import academy_lessons
    return [SITE + "academy/"] + academy_lessons.write_all(dist, ctx, page, TERMS, feed)
