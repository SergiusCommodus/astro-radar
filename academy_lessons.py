"""Astro Academy, topic 1: How a launch works (/academy/<slug>/, and /es/academy/<slug>/ from es_site.py). Five lessons, each 5 or 6 short
steps with a diagram that follows the scroll, a three question quiz and a badge kept only in this browser (src/academy.js). The timeline is one
real Falcon 9 flight each way (SpaceX's own mission pages, times approximate), so every number here is on a page listed under Sources.
Rules: ops/ACADEMY-RULES.md. Our own words; no hyphens in copy; a term is linked to the glossary under the step, never inside a sentence.

Each lesson is plain data: the English text is what the page shows and ES holds the same text in Spanish (data/es/71-lessons.json is made from
it by `python3 academy_lessons.py --es`, so the two cannot drift; tests/test_lessons.py checks the file is current)."""
import html
import json
import pathlib
import sys

SITE = "https://astroradar.io/"
CHECKED = "December 11, 2026"
HERE = pathlib.Path(__file__).resolve().parent

SX1 = ("SpaceX: a Starlink mission, February 2026 (Falcon 9, droneship landing; all times approximate)", "https://www.spacex.com/launches/sl-17-32")
SX2 = ("SpaceX: the NROL 136 mission, November 2026 (Falcon 9, landing on land; all times approximate)", "https://www.spacex.com/launches/nrol136")
SXF9 = ("SpaceX: Falcon 9", "https://www.spacex.com/vehicles/falcon-9")
GRC = ("NASA Glenn: Dynamic pressure", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/dynamic-pressure-2/")
MAXQ = ("NASA Commercial Crew: Rocket reaches Max Q", "https://www.nasa.gov/blogs/commercialcrew/2026/10/01/rocket-reaches-max-q-5/")
MECO = ("NASA Commercial Crew: first stage main engine cutoff, first and second stages separate", "https://www.nasa.gov/blogs/commercialcrew/2025/08/01/first-stage-main-engine-cutoff-first-second-stages-separate-4")
LAND = ("NASA: Falcon 9 first stage lands, second stage engine shuts down", "https://www.nasa.gov/blogs/spacestation/2026/10/01/falcon-9-first-stage-lands-second-stage-engine-shuts-down/")
MICRO = ("NASA Glenn: What is microgravity?", "https://www.nasa.gov/centers-and-facilities/glenn/what-is-microgravity/")

# the diagrams: SVG attributes only (the pages allow no inline style); an element with data-from="k" appears from step k on (academy.js)
S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'


def rocket(x, y, k=1.0, flame=True, tag=""):
    return (f'<g transform="translate({x} {y}) scale({k})"{tag}><path d="M0 -46 C9 -34 10 -14 10 20 H-10 C-10 -14 -9 -34 0 -46Z" {S}/>'
            f'<path d="M-10 6 L-18 24 L-10 20 M10 6 L18 24 L10 20" {S}/>' + (f'<path d="M-5 26 L0 42 L5 26" class="fl" {S}/>' if flame else "") + "</g>")


DIAGRAMS = {
    "countdown": (
        '<rect x="46" y="300" width="90" height="8" rx="3" fill="currentColor" opacity=".3"/>' + rocket(91, 252, 1.4, False) +
        '<path d="M178 40 V300" stroke="currentColor" stroke-width="2" opacity=".35"/>' +
        "".join(f'<g data-from="{i + 1}"><circle cx="178" cy="{y}" r="6" class="dot"/><text x="196" y="{y + 5}" class="lbl">{t}</text></g>'
                for i, (y, t) in enumerate([(52, "38 min"), (96, "35 min"), (140, "16 min"), (184, "7 min"), (228, "1 min"), (272, "3 s")])) +
        '<text x="91" y="334" text-anchor="middle" class="lbl" data-from="6">Liftoff</text>'),
    "max-q": (
        '<path d="M30 300 H300 M30 300 V50" stroke="currentColor" stroke-width="2" opacity=".35"/>'
        '<path d="M30 296 C90 290 120 120 160 100 C200 80 230 250 296 292" class="curve" ' + S + '/>'
        '<g data-from="3"><circle cx="160" cy="100" r="7" class="dot"/><text x="160" y="76" text-anchor="middle" class="lbl">Max Q</text></g>'
        '<text x="165" y="324" text-anchor="middle" class="lbl">Time after liftoff</text>'
        '<text x="14" y="60" class="lbl">Push of the air</text>' +
        '<g class="forces">' + rocket(236, 170, 0.9, True) +
        '<path d="M200 120 h-26 m8 -7 l-8 7 l8 7 M200 150 h-26 m8 -7 l-8 7 l8 7 M200 180 h-26 m8 -7 l-8 7 l8 7" ' + S + '/></g>'),
    "staging": (
        '<g class="st2">' + rocket(160, 110, 1.3, False) + '<g class="fl2" data-from="3"><path d="M153 138 L160 156 L167 138" class="fl" ' + S + '/></g></g>'
        '<g class="st1" data-move="2"><path d="M146 196 H174 V268 H146Z" ' + S + '/><path d="M146 262 L134 284 L146 276 M174 262 L186 284 L174 276" ' + S + '/></g>'
        '<g class="cone" data-move="4"><path d="M146 80 C150 60 160 48 160 48 C160 48 170 60 174 80" ' + S + '/></g>'
        '<text x="160" y="332" text-anchor="middle" class="lbl">First stage drops away</text>'),
    "landing": (
        '<path d="M30 300 H300" stroke="currentColor" stroke-width="2" opacity=".35"/><rect x="40" y="296" width="34" height="8" rx="3" fill="currentColor" opacity=".5"/>'
        '<text x="57" y="322" text-anchor="middle" class="lbl">Land</text>'
        '<path d="M214 300 h70 l-8 12 h-54z" ' + S + '/><text x="249" y="332" text-anchor="middle" class="lbl">Drone ship</text>'
        '<path d="M57 296 C57 120 90 60 120 60" class="arc" data-from="1" ' + S + '/>'
        '<path d="M120 60 C150 40 190 40 215 70" class="arc dash" data-from="2" ' + S + '/>'
        '<path d="M215 70 C230 140 242 220 249 284" class="arc" data-from="3" ' + S + '/>'
        '<g data-from="4"><path d="M249 284 l-6 14 M249 284 l6 14" ' + S + '/><circle cx="249" cy="284" r="5" class="dot"/></g>'
        '<path d="M120 60 C90 70 66 150 57 284" class="arc dash" data-from="5" ' + S + '/>'),
    "orbit": (
        '<circle cx="160" cy="470" r="230" fill="currentColor" opacity=".12"/><path d="M-70 470 A230 230 0 0 1 390 470" ' + S + '/>'
        '<path d="M160 240 C230 232 290 262 330 330" class="arc dash" data-from="2" ' + S + '/>'
        '<path d="M160 240 C260 222 340 262 340 330" class="arc dash" data-from="3" ' + S + '/>'
        '<path d="M160 240 C300 224 392 300 392 360" class="arc" data-from="4" ' + S + '/>'
        '<circle cx="160" cy="240" r="6" class="dot"/><path d="M160 240 v-60 M153 190 l7 -10 l7 10" ' + S + ' data-from="1"/>'
        '<text x="160" y="164" text-anchor="middle" class="lbl" data-from="1">Up, above the air</text>'),
}

# lessons: slug, title, intro, steps (heading, text, glossary ids), quiz ((question, (options), index of the right one, why)), sources, diagram note
# Spanish for each string is in ES below, keyed by the English string.
LESSONS = (
    {"slug": "countdown", "title": "Countdown and liftoff",
     "intro": "A launch is a countdown with a few big moments. Here they are, as one real Falcon 9 flight listed them.",
     "steps": (
         ("38 minutes to go: go for fuel", "The launch director checks that everything is ready and gives a go to start loading propellant, the fuel and oxygen the rocket burns.", ("t-minus", "go-no-go")),
         ("35 minutes to go: loading starts", "The first stage starts taking on kerosene and liquid oxygen, the two propellants it burns.", ("booster",)),
         ("16 minutes to go: the top stage fills", "The second stage starts taking on its liquid oxygen, so the whole rocket is filling at once.", ("upper-stage",)),
         ("7 minutes to go: the engines are chilled", "The engines are cooled down before liftoff. This step is called engine chill.", ()),
         ("1 minute to go: final checks", "The flight computer runs its last checks and the tanks are pressurized to flight pressure. At 45 seconds the launch director gives the final go for launch.", ("go-no-go",)),
         ("3 seconds to go: ignition", "The engine ignition sequence starts, and at zero the rocket lifts off. If a problem shows up before that, the countdown can stop, which is called a hold.", ("hold", "scrub")),
     ),
     "quiz": (
         ("What does T minus count down to?", ("Liftoff", "Landing", "Orbit"), 0, "T minus is the time left before liftoff."),
         ("When do the engines begin their ignition sequence on this flight?", ("38 minutes before liftoff", "3 seconds before liftoff", "At the moment of liftoff"), 1, "About 3 seconds before liftoff the ignition sequence starts."),
         ("What happens to the countdown clock during a hold?", ("It pauses", "It speeds up", "It starts again from the top"), 0, "A hold pauses the clock until the team is ready to go on."),
     ),
     "sources": (SX1, SX2), "also": ("launch-window", "scrub")},
    {"slug": "max-q", "title": "Max Q",
     "intro": "Early in the climb the rocket goes through the hardest push it will feel from the air. Tap the rocket to see the forces.",
     "steps": (
         ("Fast, but still in thick air", "After liftoff the rocket speeds up quickly, and for the first minute it is still low, where the air is thick.", ()),
         ("The air pushes back", "The harder the air is hit, the harder it pushes. How hard depends on two things: how fast you go, and how thick the air is.", ()),
         ("The peak is Max Q", "Speed keeps growing, but the air thins as the rocket climbs. The push of the air rises, peaks and then falls. The peak is Max Q, the moment of greatest stress on the rocket.", ("max-q",)),
         ("About a minute in", "On the Starlink flight in the example Max Q came at 1 minute 12 seconds. On the NROL 136 flight it came at 1 minute 2 seconds. It is not a fixed time: it depends on the rocket and the flight.", ()),
         ("After Max Q", "Once the peak has passed the rocket is through the worst. The air keeps thinning, so the push keeps easing as the rocket goes faster.", ("staging",)),
     ),
     "quiz": (
         ("What is Max Q?", ("The moment the air pushes hardest on the rocket", "The moment the first stage engines shut off for good", "The moment the rocket reaches orbit"), 0, "Max Q is maximum dynamic pressure: the peak push of the air."),
         ("Why does the push of the air fall after Max Q?", ("The rocket slows down a lot as it gets higher", "The air gets thinner as the rocket climbs", "The engines are shut off"), 1, "The rocket keeps speeding up, but the air thins faster."),
         ("About when does Max Q happen on these Falcon 9 flights?", ("About a minute after liftoff", "About 8 minutes after liftoff", "Just before liftoff"), 0, "Both flights reached Max Q a little over a minute after liftoff."),
     ),
     "sources": (GRC, MAXQ, SX1, SX2), "also": ("max-q",)},
    {"slug": "staging", "title": "MECO and staging",
     "intro": "A rocket gets lighter by letting go of the parts it has used up. This is how the first stage lets go.",
     "steps": (
         ("MECO: the main engines stop", "MECO means main engine cutoff. The first stage shuts down its engines. On the Starlink flight this came 2 minutes 24 seconds after liftoff.", ("meco",)),
         ("The stages separate", "A few seconds later the first and second stage separate. Pneumatic pushers between the two stages push them apart. On the same flight this was 4 seconds after MECO.", ("staging",)),
         ("The second stage lights", "A few seconds after separation the second stage lights its own engine and carries on toward orbit. On this flight, 7 seconds after the stages parted.", ("upper-stage",)),
         ("The nose shell falls away", "About 3 minutes into the flight the fairing, the shell around the satellites, is jettisoned. On the Starlink flight that was 2 minutes 55 seconds after liftoff.", ("fairing",)),
         ("Why drop anything?", "An empty stage is weight the rocket no longer needs. Letting it go leaves a lighter rocket to carry the satellites the rest of the way.", ("booster",)),
     ),
     "quiz": (
         ("What does MECO stand for?", ("Main engine cutoff", "Mission engine control", "Maximum engine capacity"), 0, "MECO is main engine cutoff."),
         ("What lights next after the stages separate?", ("The first stage engines again", "The second stage engine", "The landing legs"), 1, "The second stage lights its engine to keep climbing."),
         ("About when does the fairing fall away?", ("Before the rocket leaves the pad", "About 3 minutes into the flight", "After landing"), 1, "The fairing is jettisoned about 3 minutes into flight."),
     ),
     "sources": (SX1, SXF9, MECO), "also": ("meco", "seco")},
    {"slug": "landing", "title": "Booster landing",
     "intro": "A Falcon 9 first stage comes back and lands on its legs, either on land or on a ship at sea.",
     "steps": (
         ("It turns around", "After the stages separate the booster heads back toward the Earth. Four grid fins steer it as it comes down.", ("booster",)),
         ("A boostback burn", "On a landing on land, the booster fires its engines in a boostback burn that sends it back toward its landing zone. On the NROL 136 flight this lasted from 2 minutes 27 seconds to 3 minutes 22 seconds.", ("rtls",)),
         ("An entry burn", "As it falls back into thicker air the booster fires again, in an entry burn. On the NROL 136 flight this ran from 5 minutes 54 seconds to 6 minutes 11 seconds.", ()),
         ("A landing burn and the legs", "A last burn, the landing burn, comes just before touchdown, and the four landing legs open just before it lands. On NROL 136 it landed at 7 minutes 37 seconds, on land, at Landing Zone 4.", ()),
         ("Land or a ship", "That is a return to launch site, or RTLS. On other flights, like the Starlink one, the booster lands on a drone ship, a robotic barge in the ocean. That flight landed at 8 minutes 22 seconds. The mission page says which one a flight uses.", ("rtls", "drone-ship")),
     ),
     "quiz": (
         ("What does RTLS mean?", ("Return to launch site", "Rocket thrust limit setting", "Ready to launch soon"), 0, "RTLS is return to launch site: a landing on land near the pad."),
         ("What is a drone ship?", ("A robotic barge at sea where a booster can land", "A small plane that follows the rocket up to orbit", "A satellite that watches the launch from space"), 0, "A drone ship is a robotic ocean barge."),
         ("What opens just before touchdown?", ("The payload fairing", "The landing legs", "The grid fins"), 1, "The four landing legs open just before landing."),
     ),
     "sources": (SX2, SX1, SXF9, LAND), "also": ("rtls", "drone-ship")},
    {"slug": "orbit", "title": "Reaching orbit",
     "intro": "Getting to space is the easy part. Staying there takes speed, and nearly all of it is sideways.",
     "steps": (
         ("Up is only the start", "Going up is only the start. Height alone does not keep anything in orbit.", ()),
         ("Speed is the secret", "To stay in orbit around the Earth a satellite has to travel about 28,000 kilometers an hour, which is about 17,500 miles an hour, and sideways.", ("orbit",)),
         ("Falling around the Earth", "A satellite is always falling. It moves sideways so fast that the ground curves away as quickly as it falls. NASA puts it this way: things in orbit are falling around the Earth, not toward it.", ("orbit",)),
         ("Faster, and it goes all the way round", "Fire an object sideways harder and harder and it lands farther away. Fast enough, and it never lands: that is an orbit.", ("leo",)),
         ("Engine off", "On the Starlink flight the second stage shut its engine for the first time, SECO, 8 minutes 39 seconds after liftoff. The satellites were released about an hour in, after a second, very short burn.", ("seco",)),
     ),
     "quiz": (
         ("What keeps a satellite in orbit?", ("Sideways speed that makes it fall around the Earth", "A long invisible rope holding it to the ground", "The engines firing all the time to push it forward"), 0, "A satellite keeps falling, but moves sideways so fast that it keeps missing the Earth."),
         ("About how fast does a satellite in low Earth orbit travel?", ("About 28,000 kilometers an hour", "About 280 kilometers an hour, like a jet", "About 2,800 kilometers an hour"), 0, "NASA gives about 17,500 miles an hour, which is about 28,000 kilometers an hour."),
         ("What is SECO?", ("Second engine cutoff", "Satellite engine control", "Stage ejection and cooling"), 0, "SECO is second engine cutoff."),
     ),
     "sources": (MICRO, SX1), "also": ("orbit", "leo")},
)

import academy_apollo  # noqa: E402  (the second topic, Apollo and the Moon)
APOLLO = academy_apollo.LESSONS
import academy_rockets  # noqa: E402  (the third topic, Rockets of today)
ROCKETS = academy_rockets.LESSONS
DIAGRAMS.update(academy_rockets.DIAGRAMS)
import academy_basics  # noqa: E402  (the fourth topic, Space basics)
BASICS = academy_basics.LESSONS
DIAGRAMS.update(academy_basics.DIAGRAMS)
import academy_stars  # noqa: E402  (the fifth topic, Stars and the universe)
STARS = academy_stars.LESSONS
DIAGRAMS.update(academy_stars.DIAGRAMS)
DIAGRAMS.update(academy_apollo.DIAGRAMS)
import academy_howrockets  # noqa: E402  (How rockets work and are built)
HOWROCKETS = academy_howrockets.LESSONS
DIAGRAMS.update(academy_howrockets.DIAGRAMS)
import academy_history  # noqa: E402  (History of rockets)
HISTORY = academy_history.LESSONS
DIAGRAMS.update(academy_history.DIAGRAMS)
import academy_spacex  # noqa: E402  (How SpaceX changed the game)
SPACEX = academy_spacex.LESSONS
DIAGRAMS.update(academy_spacex.DIAGRAMS)
import academy_mars  # noqa: E402  (Mars and beyond)
MARS = academy_mars.LESSONS
DIAGRAMS.update(academy_mars.DIAGRAMS)
import academy_scopes  # noqa: E402  (Telescopes)
SCOPES = academy_scopes.LESSONS
DIAGRAMS.update(academy_scopes.DIAGRAMS)
import academy_careers  # noqa: E402  (Space careers)
CAREERS = academy_careers.LESSONS
DIAGRAMS.update(academy_careers.DIAGRAMS)
import academy_watch  # noqa: E402  (Watch a launch like a pro)
WATCH = academy_watch.LESSONS
DIAGRAMS.update(academy_watch.DIAGRAMS)
GROUPS = {"launch": LESSONS, "apollo": APOLLO, "today": ROCKETS, "basics": BASICS, "stars": STARS, "howrockets": HOWROCKETS, "history": HISTORY, "spacex": SPACEX, "mars": MARS, "scopes": SCOPES, "careers": CAREERS, "watch": WATCH}
TOPIC_TITLES = {"launch": "How a launch works", "apollo": "Apollo and the Moon", "today": "Rockets of today", "basics": "Space basics", "stars": "Stars and the universe", "howrockets": "How rockets work and are built", "history": "History of rockets", "spacex": "How SpaceX changed the game", "mars": "Mars and beyond", "scopes": "Telescopes", "careers": "Space careers", "watch": "Watch a launch like a pro"}
# topics added in Phase 11 M4: (slug, module, title); the module has LESSONS and DIAGRAMS like the others, and the topic is also listed in academy_pages.TOPICS and META
NEWTOPICS = (("orbits", "academy_orbits", "Orbits and gravity in depth"), ("weather", "academy_weather", "Space weather and the aurora"), ("iss", "academy_iss", "Life on the International Space Station"), ("sats", "academy_sats", "Satellites and GPS"), ("sites", "academy_sites", "Launch sites around the world"), ("countdown", "academy_countdown", "Reading a launch countdown"), ("moon", "academy_moon", "Artemis and the Moon today"), ("stations", "academy_stations", "Space stations"), ("astronaut", "academy_astronaut", "Life as an astronaut"), ("comets", "academy_comets", "Comets and asteroids"), ("exoworlds", "academy_exoworlds", "Worlds around other stars"), ("agencies", "academy_agencies", "Space agencies of the world"), ("skywatch", "academy_skywatch", "Watching the sky: the ISS and bright satellites"), ("eclipses", "academy_eclipses", "Moon phases and eclipses"), ("spacewalks", "academy_spacewalks", "Spacewalks and working in space"), ("engines", "academy_engines", "Rocket engines in plain words"), ("debris", "academy_debris", "Space debris and keeping orbits clean"), ("marsmissions", "academy_marsmissions", "Mars missions, one by one"), ("issparts", "academy_issparts", "The International Space Station's parts and modules"), ("eyes", "academy_eyes", "Satellites that watch the Earth"), ("landings", "academy_landings", "Reusable rockets and landings"), ("jwst", "academy_jwst", "Inside the James Webb Space Telescope"), ("sun", "academy_sun", "The Sun and solar storms"), ("blackholes", "academy_blackholes", "Black holes and neutron stars"), ("rovers", "academy_rovers", "Rovers and landers across the solar system"), ("pioneers", "academy_pioneers", "Women and pioneers of spaceflight"), ("fuels", "academy_fuels", "Rocket fuels and why they differ"), ("transfer", "academy_transfer", "How satellites get to the right orbit"), ("lifesupport", "academy_lifesupport", "Life support on spacecraft"))
import importlib  # noqa: E402
for _slug, _mod, _title in NEWTOPICS:
    _m = importlib.import_module(_mod)
    GROUPS[_slug] = _m.LESSONS
    TOPIC_TITLES[_slug] = _title
    DIAGRAMS.update(_m.DIAGRAMS)
    globals()[_slug.upper()] = _m.LESSONS
ALL = tuple(l for g in GROUPS.values() for l in g)


def topic_key(slug):
    for k, g in GROUPS.items():
        if slug in {l["slug"] for l in g}:
            return k
    return "launch"


def topic_of(slug):
    return GROUPS[topic_key(slug)]


def topic_title(slug):
    return TOPIC_TITLES[topic_key(slug)]


UI = {  # fixed words on a lesson page, with the Spanish in ES
    "back": "Astro Academy", "steps": "The steps", "quiz": "Quick check", "quizsub": "Three questions. Take your time, and try again if you miss one.",
    "check": "Check", "right": "Right.", "wrong": "Not quite. Try again.", "badge": "You finished this lesson", "badgesub": "Your badge is kept in this browser only, and shows as Done in the Academy.",
    "words": "Words in this step", "listen": "Listen", "stop": "Stop", "next": "Next lesson", "sources": "Sources", "watch": "See it on a real launch", "gowatch": "Go watch: places to see a launch",
    "save": "Save for later", "saved": "Saved for later", "share": "Share", "copylink": "Copy link", "copied": "Link copied", "learn": "Learn how a launch works", "written": "Written in our own words and checked against these pages on", "forces": "Show the forces", "hide": "Hide the forces", "note": "All times approximate, from one real flight. Other flights differ.",
    "done": "Lessons finished: ", "key": "Key idea", "outline": "In this lesson", "course": "Course progress", "mark": "Done", "start": "Start", "ok": "Done", "all": "Every lesson in this topic finished", "cert": "Make my certificate", "tapq": "Tap the rocket to see the forces",
}

CSS = """
.ls-head{margin:0 0 16px}.ls-code{display:inline-flex;align-items:center;min-height:44px;gap:0;font-size:14px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--ac-academy);text-decoration:none}
.ls-code b{font-weight:600}.ls-code span::before{content:"\\00b7";margin:0 .5em}
.ls-head h1{margin:6px 0 10px}.ls-meta{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;margin:0 0 12px;font-size:14px;color:var(--fg-2)}.ls-meta .btn{min-height:44px;flex:0 0 auto}
.ls-dots{display:flex;gap:6px;margin:0;padding:0;list-style:none}.ls-dots li{max-width:none}
.ls-dots a{position:relative;display:block;width:28px;height:44px;text-decoration:none}
.ls-dots a::before{content:"";position:absolute;left:0;right:0;top:19px;height:6px;border-radius:3px;background:var(--line-c);opacity:.28}
.ls-dots a.done::before{background:var(--ac-academy);opacity:1}.ls-dots a[aria-current]::before{opacity:1;background:var(--fg)}
.ls-dots .ac-ok{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.ls-bar{position:fixed;top:0;left:0;right:0;height:3px;z-index:70;pointer-events:none}
.ls-bar i{display:block;height:100%;background:var(--ac-academy);transform-origin:0 50%;transform:scaleX(0)}
.ls-key{margin:0 0 22px;padding:16px 18px;border-radius:16px;background:var(--surface);border-left:3px solid var(--ac-academy)}
.ls-key b{display:block;margin-bottom:4px;font-size:14px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--ac-academy)}
.ls-key p{margin:0;max-width:68ch;font-size:18px;line-height:1.5;color:var(--fg)}
.ls-wrap{display:block}.ls-out{display:none}
@media (min-width:1100px){.ls-wrap{display:grid;grid-template-columns:220px minmax(0,1fr);gap:0 40px;align-items:start}
.ls-out{display:block;position:sticky;top:84px;font-size:14px}.ls-out b{display:block;margin-bottom:8px;font-size:14px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--fg-2)}
.ls-out ol{margin:0;padding:0;list-style:none;display:grid;gap:2px}.ls-out li{max-width:none}
.ls-out a{display:block;padding:8px 0 8px 12px;border-left:2px solid var(--line-c);color:var(--fg-2);text-decoration:none;line-height:1.3}
.ls-out a[aria-current]{border-left-color:var(--ac-academy);color:var(--fg)}}
.ac-step{counter-increment:st}.ac-steps{counter-reset:st}
.ac-step h3::before{content:counter(st);display:inline-grid;place-items:center;width:28px;height:28px;margin-right:10px;border-radius:50%;background:var(--surface-2);color:var(--ac-academy);font-size:14px;font-weight:600;vertical-align:2px}
.ac-step.cur{border-top-color:var(--ac-academy)}
.ac-quiz{margin-top:24px;padding:20px;border-radius:16px;background:var(--surface);border:0}.ac-quiz h2{margin-top:0}
.ac-done{margin-top:16px;padding:18px 20px;border-radius:16px;background:var(--surface);border:0;border-left:3px solid var(--go)}
.ac-next{padding:0;border:0;margin-top:20px}.ac-next h2{margin-top:24px}
.ac-nc{display:grid;gap:2px;padding:18px 20px;border-radius:16px;background:var(--surface-2);text-decoration:none;color:var(--fg);position:relative}
.ac-nc small{font-size:14px;color:var(--ac-academy);font-weight:600;letter-spacing:.08em;text-transform:uppercase}.ac-nc b{font-size:20px}
.ac-nc::after{content:"";position:absolute;right:20px;top:50%;width:10px;height:10px;margin-top:-5px;border-top:2px solid var(--ac-academy);border-right:2px solid var(--ac-academy);transform:rotate(45deg)}
.ac-lesson{display:grid;gap:var(--s5)}
.ac-fig{position:sticky;top:64px;z-index:2;margin:8px 0 0;padding:12px;border-radius:16px;background:var(--bg-2,var(--bg));color:var(--fg-2)}
.ac-fig svg{display:block;width:100%;max-width:360px;height:auto;max-height:34vh;margin:0 auto;overflow:visible}
@media (min-width:900px){.ac-fig svg{max-width:520px;max-height:44vh}}
.ac-fig .lbl{fill:currentColor;font-size:15px;font-family:inherit}
.ac-fig .dot{fill:var(--cool)}
.ac-fig .lbl.sm{font-size:12px}
.ac-fig .curve,.ac-fig .arc,.ac-fig .cone path{stroke:var(--cool)}
.ac-fig .arc.dash{stroke-dasharray:6 6}
.ac-fig.acjs [data-from]{opacity:0;transition:opacity .4s}
.ac-fig.acjs [data-from].on{opacity:1}
.ac-fig .forces{opacity:.35;transition:opacity .3s}.ac-fig.q-on .forces{opacity:1}
.ac-fig .st1{transition:transform .5s}.ac-fig .st1.on{transform:translateY(24px)}
.ac-fig .cone{transition:transform .5s,opacity .4s}.ac-fig .cone.on{transform:translateY(-30px);opacity:0}
.ac-fig .fl{stroke:var(--amber)}
.ac-step{padding:18px 0;border-top:1px solid var(--line-c);min-height:30vh}
.ac-step h3{margin:0 0 6px;font-size:20px}
.ac-step p{margin:0;font-size:17px;color:var(--fg-2);max-width:68ch}
.ac-step .ac-w{margin-top:10px;font-size:14px;color:var(--fg-3)}
.ac-step .ac-w a{position:relative;margin-right:10px}
.ac-step .ac-w a::after{content:"";position:absolute;left:-4px;right:-4px;top:50%;height:44px;transform:translateY(-50%)}
.ac-step.cur{border-top-color:var(--cool)}
.ac-quiz,.ac-done,.ac-next{padding:18px 0;border-top:1px solid var(--line-c)}
.ac-q{margin:18px 0;padding:0;border:0}
.ac-q legend{font-size:17px;font-weight:600;color:var(--fg);padding:0}
.ac-q label{display:flex;align-items:center;gap:12px;min-height:44px;padding:6px 0;font-size:16px;color:var(--fg-2)}
.ac-q input{flex:none;width:24px;height:24px;margin:0;accent-color:var(--cool)}
@media (max-width:900px){.ac-q input{width:44px;height:44px}}
.ac-q .ac-fb{min-height:22px;margin:4px 0 0;font-size:16px;color:var(--fg-2)}
.ac-q .ac-fb.ok{color:var(--go)}
.ac-tools{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin:6px 0 0}
.ac-done[hidden]{display:none}
.ac-done h2{margin-top:0}
.ac-note{font-size:14px;color:var(--fg-3)}
.learn{display:flex;flex-wrap:wrap;gap:0 14px;margin:18px 0 0;font-size:14px;color:var(--fg-3)}
.learn span{flex:1 0 100%}
.learn a{position:relative;display:inline-block;min-height:24px;line-height:24px}
.learn a::after{content:"";position:absolute;left:-3px;right:-3px;top:50%;height:44px;transform:translateY(-50%)}
@media (prefers-reduced-motion:reduce){.ac-fig [data-from],.ac-fig .st1,.ac-fig .cone,.ac-fig .forces{transition:none}}
"""


LABELS = academy_apollo.LABELS + academy_howrockets.LABELS + academy_history.LABELS + academy_basics.LABELS + academy_stars.LABELS + ("38 min", "35 min", "16 min", "7 min", "1 min", "3 s", "Liftoff", "Max Q", "Time after liftoff", "Push of the air", "First stage drops away", "Land", "Drone ship", "Up, above the air", "How a launch works", "Apollo and the Moon", "Rockets of today", "Space basics", "Stars and the universe")


def _t(i, terms):
    return next((t for t in terms if t[0] == i), None)


def figure(slug):
    q = ""
    if slug == "max-q":
        q = f'<button class="btn" type="button" id="acForces" aria-pressed="false">{UI["forces"]}</button>'
    return (f'<figure class="ac-fig" id="acFig" data-lesson="{slug}"><svg viewBox="0 0 360 360" role="img" aria-label="{html.escape(next(l for l in ALL if l["slug"] == slug)["title"])}">'
            + DIAGRAMS[slug] + "</svg></figure>" + (f'<p class="ac-tools">{q}</p>' if q else ""))


def shown_order(slug, qi, n):
    """the order a question's options are shown in (Phase 17 E2): the lesson data lists the right answer first in 79 percent of questions and the right answer is the longest
    in most, so a reader could pass by always taking the first; the order is mixed, the same on every build (seeded by the lesson and the question), and each option keeps its
    own value, so data-right and the Spanish twin are unchanged"""
    import random
    import zlib
    o = list(range(n))
    random.Random(zlib.crc32(f"{slug}:{qi}".encode())).shuffle(o)
    return o


def course_of(slug):
    """(topic slug, topic title, course code, lessons) of the course a lesson belongs to"""
    import academy_pages
    ts = topic_key(slug)
    return ts, TOPIC_TITLES[ts], academy_pages.META[ts][0], GROUPS[ts]


def lesson_page(lesson, ctx, page, terms, feed=None, card=False):
    e = html.escape
    slug = lesson["slug"]
    n = len(lesson["steps"])
    steps = []
    for i, (h, body, ids) in enumerate(lesson["steps"], 1):
        w = ""
        known = [t for t in (_t(x, terms) for x in ids) if t]
        if known:
            w = f'<p class="ac-w">{e(UI["words"])} ' + " ".join(f'<a href="/academy/#{e(t[0])}" title="{e(t[2])}">{e(t[1])}</a>' for t in known) + "</p>"
        steps.append(f'<section class="ac-step" id="s{i}" data-step="{i}"><h3>{e(h)}</h3><p>{e(body)}</p>{w}</section>')
    quiz = []
    for qi, (q, opts, right, why) in enumerate(lesson["quiz"]):
        quiz.append(f'<fieldset class="ac-q" data-right="{right}" data-why="{e(why)}"><legend>{e(q)}</legend>'
                    + "".join(f'<label><input type="radio" name="q{qi}" value="{oi}"> {e(opts[oi])}</label>' for oi in shown_order(slug, qi, len(opts)))
                    + '<p class="ac-fb" aria-live="polite"></p></fieldset>')
    group = topic_of(slug)
    order = [l["slug"] for l in group]
    nxt = ""
    if order.index(slug) < len(order) - 1:
        nl = group[order.index(slug) + 1]
        nxt = f'<div class="ac-next"><a class="ac-nc" href="/academy/{e(nl["slug"])}/"><small>{e(UI["next"])}</small><b>{e(nl["title"])}</b></a></div>'
    import academy_fresh
    src = ('<details class="fold">\n<summary><h2>' + e(UI["sources"]) + "</h2></summary>\n<p>"
           + e(UI["written"] + " " + academy_fresh.text(topic_key(slug)) + ".") + '</p><ul class="nl">'
           + "".join(f'<li><a href="{e(u)}" lang="en" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in lesson["sources"]) + "</ul></details>\n")
    watch = _watch(feed, ctx, e)
    if slug.startswith("watch-"):
        watch += f'<p class="ac-note"><a href="/guide/">{e(UI["gowatch"])}</a></p>'
    ts, ttitle, code, _g = course_of(slug)
    pos = order.index(slug) + 1
    import academy_pages
    mins = academy_pages.minutes([lesson])
    dots = "".join(f'<li><a href="/academy/{e(l["slug"])}/" title="{e(l["title"])}" aria-label="{e(l["title"])}"' + (' aria-current="page"' if l["slug"] == slug else "")
                   + f' data-slug="{e(l["slug"])}"><span class="ac-ok" data-slug="{e(l["slug"])}" hidden>{e(UI["mark"])}</span></a></li>' for l in group)
    head_html = (f'<header class="ls-head"><a class="ls-code" href="/academy/course/{e(ts)}/"><b>{e(code)}</b><span>{e(ttitle)}</span></a><h1>{e(lesson["title"])}</h1>'
                 f'<p class="ls-meta"><span>Lesson {pos} of {len(order)}</span><span>{mins} min read</span>'
                 f'<button class="btn" type="button" id="acListen" data-listen="{e(UI["listen"])}" data-stop="{e(UI["stop"])}" hidden>{e(UI["listen"])}</button>'
                 f'<button class="btn" type="button" id="acSave" aria-pressed="false" data-off="{e(UI["save"])}" data-on="{e(UI["saved"])}" hidden>{e(UI["save"])}</button>'
                 f'<button class="btn" type="button" data-sharebtn data-share="{e(UI["share"])}" data-copy="{e(UI["copylink"])}" data-copied="{e(UI["copied"])}" hidden>{e(UI["share"])}</button></p>'
                 f'<ol class="ls-dots" aria-label="{e(UI["course"])}">{dots}</ol></header>\n<div class="ls-bar" aria-hidden="true"><i id="acBar"></i></div>\n')
    outline = (f'<nav class="ls-out" aria-label="{e(UI["outline"])}"><b>{e(UI["outline"])}</b><ol>'
               + "".join(f'<li><a href="#s{i}">{e(h)}</a></li>' for i, (h, _b, _i) in enumerate(lesson["steps"], 1)) + "</ol></nav>")
    body = (f'<aside class="ls-key"><b>{e(UI["key"])}</b><p>{e(lesson["intro"])}</p></aside>\n'
            f'<div class="ls-wrap">{outline}'
            f'<div class="ac-lesson" id="acLesson" data-slug="{slug}" data-n="{n}" data-topic="{e(topic_title(slug))}" data-topic-key="{e(topic_key(slug))}" data-slugs="{e(" ".join(order))}" data-names="{e("|".join(l["title"] for l in group))}">' + figure(slug)
            + f'<div class="ac-steps" aria-label="{e(UI["steps"])}">' + "".join(steps) + "</div>"
            + f'<form class="ac-quiz" id="acQuiz" novalidate><h2>{e(UI["quiz"])}</h2><p>{e(UI["quizsub"])}</p>' + "".join(quiz)
            + f'<button class="btn pri" type="submit">{e(UI["check"])}</button></form>'
            + f'<div class="ac-done" id="acDone" hidden role="status"><h2>{e(UI["badge"])}</h2><p>{e(UI["badgesub"])}</p></div>'
            + nxt + watch + "</div></div>" + src + f'<p class="ac-note">{e(UI["note"])}</p>\n')
    desc = lesson["intro"]
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": lesson["title"], "description": desc, "url": SITE + f"academy/{slug}/",
          "inLanguage": "en", "isAccessibleForFree": True, "learningResourceType": "lesson", "timeRequired": f"PT{mins}M",
          "educationalLevel": academy_pages.META[ts][1], "isPartOf": {"@type": "Course", "name": ttitle, "url": SITE + f"academy/course/{ts}/"},
          "provider": {"@type": "Organization", "name": "Astro Radar", "url": SITE}, "position": pos}
    head = f'<script src="/academy.js" defer></script>\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n"
    return page("academy/" + slug, lesson["title"], desc, body, ctx, here="academy", head=head, script=True, band=head_html,
                image=(SITE + f"academy/{slug}/share.jpg") if card else None)


def _watch(feed, ctx, e):
    """the lesson ends on a real launch: the next upcoming one in the feed"""
    import academy_pages
    nl = academy_pages.next_launch(feed, ctx)
    return f'<div class="ac-next"><h2>{e(UI["watch"])}</h2>{nl}</div>' if nl else ""


def share_card(lesson, path):
    """The lesson's own link preview (og:image), 1200 by 630 JPEG under 40 KB: deep space with a few stars, ASTRO ACADEMY and the course code, the lesson's
    title as large as fits and its intro line, the Astro Radar mark. Made from the lesson's own text only. Without Pillow returns False (the page keeps the
    site's image)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    import random
    import zlib
    here = pathlib.Path(__file__).resolve().parent
    W, H = 1200, 630

    def font(n, size):
        try:
            return ImageFont.truetype(str(here / "assets" / "fonts" / n), size)
        except OSError:
            return ImageFont.load_default(size)
    im = Image.new("RGB", (W, H), (3, 5, 11))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(round(3 + 3 * k), round(5 + 5 * k), round(11 + 13 * k)))
    rnd = random.Random(zlib.crc32(lesson["slug"].encode()))
    for _ in range(110):
        x, y, a = rnd.randrange(W), rnd.randrange(H), rnd.randrange(60, 210)
        d.point((x, y), fill=(a, a, min(255, a + 25)))
    ts, ttitle, code, _g = course_of(lesson["slug"])
    gold, white, dim = (240, 201, 107), (238, 240, 255), (160, 172, 205)
    d.text((72, 64), "ASTRO ACADEMY", font=font("barlow-condensed-600.woff2", 34), fill=gold)
    d.text((72, 108), f"{code}  {ttitle}".upper(), font=font("barlow-600.woff2", 26), fill=dim)
    name = lesson["title"].upper()
    size = 140
    while size > 60:
        f = font("barlow-condensed-600.woff2", size)
        words, lines, cur = name.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= W - 144:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if len(lines) <= 2 and all(d.textlength(x, font=f) <= W - 144 for x in lines):
            break
        size -= 6
    y = 190
    for ln in lines:
        d.text((72, y), ln, font=f, fill=white)
        y += int(size * 1.02)
    f2 = font("barlow-400.woff2", 32)
    words, cur, y = lesson["intro"].split(), "", y + 18
    for w in words + [None]:
        t = (cur + " " + w).strip() if w else cur
        if w is None or d.textlength(t, font=f2) > W - 144:
            if y < H - 70:
                d.text((72, y), cur + ("..." if w is not None and y + 44 >= H - 70 else ""), font=f2, fill=dim)
            y += 44
            cur = w or ""
        else:
            cur = t
    mk = here / "assets" / "apple-touch-icon.png"
    if mk.exists():
        im.paste(Image.open(mk).convert("RGB").resize((44, 44), Image.LANCZOS), (W - 72 - 240, H - 76))
    d.text((W - 72 - 180, H - 70), "ASTRO RADAR", font=font("barlow-condensed-600.woff2", 30), fill=white)
    im.save(path, "JPEG", quality=80, optimize=True)
    return True


def write_all(dist, ctx, page, terms, feed=None):
    out = []
    for l in ALL:
        d = dist / "academy" / l["slug"]
        d.mkdir(parents=True, exist_ok=True)
        card = share_card(l, d / "share.jpg")
        (d / "index.html").write_text(lesson_page(l, ctx, page, terms, feed, card), encoding="utf-8")
        out.append(SITE + f"academy/{l['slug']}/")
    return out


def strings():
    """every English string a lesson page shows, in order (the Spanish file holds each one)"""
    import academy_fresh
    out = [t for t in UI.values()] + list(LABELS) + [UI["written"] + " " + academy_fresh.text(c) + "." for c in sorted({topic_key(l["slug"]) for l in ALL})]
    for l in ALL:
        out += [l["title"], l["intro"]]
        for h, b, _ in l["steps"]:
            out += [h, b]
        for q, opts, _, why in l["quiz"]:
            out += [q, *opts, why]
        out += [t for t, _ in l["sources"]]
    return out


if __name__ == "__main__":
    if "--strings" in sys.argv:
        print(json.dumps(strings(), ensure_ascii=False, indent=1))
