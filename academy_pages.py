"""Astro Academy (/academy/, and /es/academy/ from es_site.py): how rockets and launches work, in plain words, for curious adults and teens.
Phase 2 part 1: the home (the five topics, the next real launch to watch) and the glossary. The lessons are added topic by topic (ops/QUEUE.md,
docs/ACADEMY.md); a topic without lessons says so instead of linking nowhere. Rules for everything here: ops/ACADEMY-RULES.md. Facts only from NASA, ESA
or the provider's own pages, each with the day it was checked (SOURCES); our own words; nothing that looks live that is not."""
import html
import json

import academy_art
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
    ("orbits", "Orbits and gravity in depth", "Why a satellite stays up, how the planets move, how a burn changes an orbit and the five Lagrange points, in NASA's own words.", "ORBITS"),
    ("weather", "Space weather and the aurora", "The Sun's wind and flares, the aurora, and what space weather can do, in NOAA's own words.", "WEATHER"),
    ("iss", "Life on the International Space Station", "Size, orbit, sleep, food, water and spacewalks aboard the station, in NASA's and the Canadian Space Agency's own words.", "ISS"),
    ("sats", "Satellites and GPS", "What satellites do, how GPS finds you, weather satellites and space junk, in the words of NASA, NOAA and GPS.gov.", "SATS"),
    ("sites", "Launch sites around the world", "Why sites sit near the equator and the sea, the United States, the world and which orbit each reaches, in the words of NASA, ESA, ISRO and the CNSA.", "SITES"),
    ("watch", "Watch a launch like a pro", "What to bring, photographing a launch, reading the countdown, sound and safety.", "WATCH"),
    ("countdown", "Reading a launch countdown", "What T minus means, holds and scrubs, the go or no go poll and launch windows, in the words of NASA.", "COUNTDOWN"),
    ("moon", "Artemis and the Moon today", "Why we are going back, the rocket, the capsule and the landers, a mission step by step and what is new since Apollo, in NASA's words.", "MOON"),
    ("stations", "Space stations", "Salyut, Skylab and Mir, how the International Space Station was built, China's Tiangong and what comes after, in NASA's and CMSA's words.", "STATIONS"),
    ("astronaut", "Life as an astronaut", "What the job is, how astronauts train, a day in space and coming home, in NASA's and ESA's words.", "ASTRONAUT"),
    ("comets", "Comets and asteroids", "What they are, where they live, the missions that visited and sampled them and how NASA watches for close ones.", "COMETS"),
    ("agencies", "Space agencies of the world", "Who NASA, ESA, ISRO, the CSA and the launch companies are, where they launch from and how they work together, in their own words.", "AGENCIES"),
    ("skywatch", "Watching the sky: the ISS and bright satellites", "What a pass is, why the station shines, why dawn and dusk are best and how to find it, in the words of NASA and ESA.", "SKYWATCH"),
    ("eclipses", "Moon phases and eclipses", "Why the Moon changes shape, why we see one side, how eclipses happen and how to watch the Sun safely, in NASA's words.", "ECLIPSES"),
    ("spacewalks", "Spacewalks and working in space", "Why people go outside, how the suit keeps them alive, how they practice and what a spacewalk is like, in NASA's and ESA's words.", "SPACEWALKS"),
    ("engines", "Rocket engines in plain words", "How solid, liquid and ion engines work, how a rocket steers and the RS 25 that flew on the shuttle and flies on SLS, in NASA's words.", "ENGINES"),
    ("debris", "Space debris and keeping orbits clean", "What debris is, how fast it moves, how it is tracked and dodged, the habits that stop it and the ideas for removing it, in the words of NASA and ESA.", "DEBRIS"),
    ("marsmissions", "Mars missions, one by one", "Viking, Pathfinder, Phoenix, the orbiters and today's rovers, a Mars day and year and how messages cross, in NASA's words.", "MARSMISSIONS"),
    ("issparts", "The International Space Station's parts and modules", "The modules and segments one by one: who provided each, when it arrived and how the truss, arrays, robot arms and ports fit together, in the words of NASA, ESA, JAXA and the CSA.", "ISSPARTS"),
    ("eyes", "Satellites that watch the Earth", "How high and low satellites see storms, land and the whole globe, and what resolution means, in the words of NOAA, NASA and USGS.", "EYES"),
    ("landings", "Reusable rockets and landings", "How rockets and spacecraft come home, what gets reused and what does not, and how Europe and India practice landing, in the words of NASA, ESA, DLR and ISRO.", "LANDINGS"),
    ("jwst", "Inside the James Webb Space Telescope", "Who built Webb, how it reached its far orbit and unfolded, why it must stay so cold, and what it has found, in the words of NASA, ESA and the Canadian Space Agency.", "JWST"),
    ("sun", "The Sun and solar storms", "What the Sun is made of, its spots and its cycle, how it erupts, the spacecraft that watch it and the great storm of May 2024, in the words of NASA and NOAA.", "SUN"),
    ("blackholes", "Black holes and neutron stars", "How big stars die, what neutron stars, pulsars and black holes are, the first pictures of black holes and the ripples they send through space, in the words of NASA, NSF, LIGO and ESA.", "BLACKHOLES"),
    ("rovers", "Rovers and landers across the solar system", "How machines have landed, rolled, hopped and flown on the Moon, Venus, Titan, comets and asteroids, in the words of NASA, ESA, JAXA and CNSA.", "ROVERS"),
    ("pioneers", "Women and pioneers of spaceflight", "The first people in orbit, the women who flew and led, and the mathematicians behind the flights, in the words of NASA, JAXA and the Canadian Space Agency.", "PIONEERS"),
    ("fuels", "Rocket fuels and why they differ", "What rockets burn and why: the oxidizer, solid propellant, kerosene, liquid hydrogen, methane and propellants that ignite on contact, in the words of NASA and ESA.", "FUELS"),
    ("transfer", "How satellites get to the right orbit", "Parking orbits, the climb to geostationary orbit, why launch latitude matters, gravity assists and the roads to the Moon and L2, in the words of NASA, JPL and ESA.", "TRANSFER"),
    ("lifesupport", "Life support on spacecraft", "How a spacecraft makes air, recycles water, feeds its crew, sheds heat and blocks radiation, and how Orion and its suits keep four people alive, in the words of NASA and ESA.", "LIFESUPPORT"),
    ("exoworlds", "Worlds around other stars", "How many we know, how we find them, the kinds of faraway worlds and what the next telescopes look for, in NASA's and ESA's words.", "EXOWORLDS"),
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

CSS = academy_art.CSS + """
.cp .kick a{color:var(--bd);text-decoration:none}.cp .ls-code{display:inline-flex;margin:0;font-size:14px;letter-spacing:.1em;text-transform:uppercase;color:var(--fg-2)}.cp .ls-code span::before{content:"\\00b7";margin:0 .5em}.cp .ls-code b{font-weight:600}
.cp-art{position:absolute;right:0;top:0;bottom:0;width:50%;z-index:-1;-webkit-mask-image:linear-gradient(90deg,transparent,#000 55%);mask-image:linear-gradient(90deg,transparent,#000 55%)}.cp-art .ar{height:100%}
.cp-facts{display:flex;flex-wrap:wrap;gap:6px 22px;margin:14px 0;padding:0;list-style:none;font-size:15px;color:var(--fg-2)}.cp-facts li{max-width:none}
.cp-go{display:flex;align-items:center;gap:14px}.cp-go .btn{flex:0 0 auto}
.cp-syl{margin:0;padding:0;list-style:none;display:grid;gap:10px;counter-reset:sy}
.cp-syl li{max-width:none;counter-increment:sy;display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:16px;background:var(--surface)}
.cp-syl li::before{content:counter(sy);flex:none;display:grid;place-items:center;width:32px;height:32px;border-radius:50%;background:var(--surface-2);color:var(--ac-academy);font-weight:600}
.cp-syl a{flex:1;min-width:0;display:grid;gap:2px;text-decoration:none;color:var(--fg)}.cp-syl a b{font-size:18px}.cp-syl a span{font-size:15px;color:var(--fg-2)}
.cp-cert{display:flex;flex-wrap:wrap;gap:20px 28px;align-items:center}
.cp-card{flex:none;width:220px;aspect-ratio:4/5;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:18px;text-align:center;border-radius:12px;background:var(--surface-2);box-shadow:inset 0 0 0 1px var(--ac-academy)}
.cp-card small{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--fg-2)}.cp-card b{font:600 34px/1 "Barlow Condensed",Arial Narrow,sans-serif;text-transform:uppercase}
.cp-card span{font-size:13px;color:var(--fg-2)}.cp-card strong{font:600 22px/1.1 "Barlow Condensed",Arial Narrow,sans-serif;text-transform:uppercase;color:var(--ac-academy)}
.cp-ct{flex:1;min-width:240px}.cp-ct p{margin:0 0 8px;color:var(--fg-2)}
.band{--bd:var(--ac-academy);position:relative;overflow:hidden;isolation:isolate;margin:0 0 20px;padding:28px 22px 22px;border-radius:20px;background:var(--surface)}
.band::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,var(--bd),transparent 80%);opacity:.12}
.band .kick{margin:0;font-size:14px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--bd)}
.band h1{margin:6px 0 10px}.band .lede{margin:0 0 16px;max-width:46ch;font-size:17px;color:var(--fg-2)}
.band .stats{display:flex;flex-wrap:wrap;align-items:center;gap:6px 22px;font-size:14px;color:var(--fg-2)}
.band .stats b{margin-right:4px;font-family:"Barlow Condensed",Arial Narrow,sans-serif;font-size:22px;font-weight:600;color:var(--fg)}
.band .stats .q{margin-left:auto;color:var(--bd)}
.ac-cont{display:flex;align-items:center;gap:14px;margin:0 0 6px;padding:14px 16px;border-radius:16px;background:var(--surface);border-left:3px solid var(--ac-academy)}
.ac-cont[hidden],.ac-learn[hidden],.ac-saved[hidden]{display:none}.ac-fcl{display:block}.ac-fcl a{display:inline-flex;align-items:center;min-height:44px}.ac-saved h2{margin:8px 0 4px}.ac-learn{margin:0 0 12px;font-size:var(--t-s,15px);color:var(--fg-2)}
.ac-cont .t{flex:1;min-width:0;display:grid;gap:2px}.ac-cont small{font-size:14px;color:var(--fg-2)}.ac-cont strong{font-size:18px;font-weight:600}.ac-cont span{font-size:14px;color:var(--fg-2)}
.ring{flex:none;width:32px;height:32px}.ring.ac-bigr{width:56px;height:56px}
.ac-path{padding:20px 0;border-top:1px solid var(--line-c)}.ac-ph{display:flex;gap:16px;align-items:flex-start}.ac-ph h2{margin:0 0 4px}.ac-ph p{margin:4px 0}
.ac-pn{color:var(--fg-2);font-size:15px}
.ring .rb,.ring .rf{fill:none;stroke-width:3.2}.ring .rb{stroke:var(--line-c);stroke-opacity:.25}.ring .rf{stroke:var(--ac-academy);stroke-linecap:round}
.ph-grid,.ac-c-grid{display:grid;gap:12px;list-style:none;margin:0;padding:0;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
main.info>.ph-grid,main.info>.ac-c-grid{max-width:none}
.info .ph-grid li,.info .ac-c,.info .ac-c-d li{max-width:none}
.ac-ph,.ac-c-b h3 a,.ac-ph:hover{text-decoration:none}
.ac-ph{display:grid;gap:2px;height:100%;padding:16px;border-radius:16px;background:var(--surface-2);color:var(--fg)}
.ac-ph b{font-size:18px}.ac-ph span{font-size:15px;color:var(--fg-2)}.ac-ph .m{display:flex;flex-wrap:wrap;gap:0 12px}.ac-ph i{font-style:normal;font-size:14px;color:var(--ac-academy)}
.ac-f{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.ac-f[hidden]{display:none}
.ac-f button{min-height:44px;padding:0 16px;border:0;border-radius:22px;background:var(--surface-2);color:var(--fg-2);font:inherit;font-size:14px;cursor:pointer}
.ac-f button[aria-pressed="true"]{background:var(--ac-academy);color:var(--bg);font-weight:600}
.ac-c-grid{gap:16px;grid-template-columns:repeat(auto-fill,minmax(min(270px,100%),1fr))}.ac-c[hidden]{display:none}
.ac-c{position:relative;display:flex;flex-direction:column;border-radius:16px;overflow:hidden;background:var(--surface)}
.ac-c-top{position:relative;height:128px;background:var(--surface-2)}
.ac-c-code{position:absolute;left:12px;top:10px;padding:2px 8px;border-radius:8px;background:var(--bg);font-size:14px;font-weight:600;letter-spacing:.12em}
.ac-c-b{display:flex;flex-direction:column;gap:6px;padding:14px 16px 8px;flex:1}
main.info .ac-c-b h3{margin:0;font-size:24px;line-height:1.1;text-transform:uppercase}.ac-c-b h3 a{color:var(--fg)}.ac-c-b h3 a::after{content:"";position:absolute;inset:0;bottom:48px}
.ac-c-b p{margin:0;font-size:15px;color:var(--fg-2)}
.ac-c-m{white-space:nowrap;flex-wrap:wrap;display:flex;align-items:center;gap:10px;margin-top:auto;padding-top:8px;font-size:14px;color:var(--fg-2)}.ac-c-m .ring{margin-left:auto}
.lvl{padding:1px 9px;border-radius:10px;background:rgba(240,201,107,.14);color:var(--ac-academy)}
.ac-c-d{position:relative;z-index:1;padding:0 16px}.ac-c-d summary{min-height:44px;display:flex;align-items:center;font-size:14px;color:var(--ac-academy);cursor:pointer}
.ac-c-d ol{margin:0 0 12px;padding-left:20px;font-size:15px}.ac-c-d li{display:flex;align-items:center;flex-wrap:wrap;gap:0 10px;min-height:44px}
.ac-c-d li a{position:relative;color:var(--fg)}.ac-ok{font-size:14px;color:var(--go)}
@media (prefers-reduced-motion:no-preference){.ring .rf{transition:stroke-dashoffset .5s}}
@media (max-width:699px){.ac-c-top{height:96px}.band{padding:22px 16px 18px}.cp-art{position:relative;right:auto;top:auto;bottom:auto;z-index:0;width:calc(100% + 32px);height:132px;margin:-22px -16px 14px;-webkit-mask-image:linear-gradient(180deg,#000 62%,transparent);mask-image:linear-gradient(180deg,#000 62%,transparent)}.ac-cont{flex-wrap:wrap}.ac-cont .btn{width:100%}}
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


# course meta (Phase 11 M1): the course code, the level and the cover. Levels are only the two the lessons are written for.
META = {
    "launch": ("AA 101", "Beginner"), "basics": ("AA 102", "Beginner"), "apollo": ("AA 103", "Beginner"), "today": ("AA 104", "Beginner"),
    "watch": ("AA 105", "Beginner"), "howrockets": ("AA 201", "Intermediate"), "history": ("AA 202", "Intermediate"),
    "spacex": ("AA 203", "Intermediate"), "stars": ("AA 204", "Intermediate"), "mars": ("AA 301", "Intermediate"),
    "scopes": ("AA 302", "Intermediate"), "careers": ("AA 303", "Intermediate"), "orbits": ("AA 205", "Intermediate"), "weather": ("AA 206", "Intermediate"), "iss": ("AA 207", "Intermediate"), "sats": ("AA 208", "Intermediate"), "sites": ("AA 209", "Intermediate"), "countdown": ("AA 106", "Beginner"), "moon": ("AA 304", "Intermediate"), "stations": ("AA 305", "Intermediate"), "agencies": ("AA 107", "Beginner"), "skywatch": ("AA 108", "Beginner"), "eclipses": ("AA 109", "Beginner"), "spacewalks": ("AA 309", "Intermediate"), "engines": ("AA 210", "Intermediate"), "debris": ("AA 310", "Intermediate"), "issparts": ("AA 312", "Intermediate"), "eyes": ("AA 313", "Intermediate"), "astronaut": ("AA 306", "Intermediate"), "comets": ("AA 307", "Intermediate"), "exoworlds": ("AA 308", "Intermediate"), "marsmissions": ("AA 311", "Intermediate"), "landings": ("AA 314", "Intermediate"), "jwst": ("AA 315", "Intermediate"), "sun": ("AA 211", "Intermediate"), "blackholes": ("AA 316", "Intermediate"), "rovers": ("AA 317", "Intermediate"), "pioneers": ("AA 110", "Beginner"), "fuels": ("AA 212", "Intermediate"), "transfer": ("AA 213", "Intermediate"), "lifesupport": ("AA 318", "Intermediate"),
}
# learning paths: (name, one line, the courses in order)
PATHS = (
    ("Start here", "The basics, in a few short lessons.", ("launch", "basics", "agencies", "pioneers")),
    ("Launch watcher", "Read a countdown and plan a viewing.", ("launch", "countdown", "watch", "sites", "today", "skywatch")),
    ("Space nerd", "Engines, telescopes, the Moon, small bodies and other worlds.", ("howrockets", "engines", "landings", "scopes", "mars", "marsmissions", "moon", "eclipses", "comets", "exoworlds", "stars", "jwst", "sun", "blackholes", "rovers", "fuels")),
    ("Life in orbit", "How things stay up, and how people live up there.", ("orbits", "iss", "stations", "issparts", "astronaut", "spacewalks", "debris", "sats", "eyes", "weather", "transfer", "lifesupport")),
)
def cover(key):
    """the card picture: an original scene drawn by academy_art.py, the same family for every course"""
    import academy_art
    return academy_art.scene(key)


def ring(cls="ring"):
    """a progress ring; academy.js sets the offset from this browser's finished lessons (nothing is sent anywhere)"""
    return (f'<svg class="{cls}" viewBox="0 0 36 36" aria-hidden="true" focusable="false"><circle class="rb" cx="18" cy="18" r="15"/>'
            '<circle class="rf" cx="18" cy="18" r="15" stroke-dasharray="94.25" stroke-dashoffset="94.25" transform="rotate(-90 18 18)"/></svg>')


def minutes(ls):
    """reading time of a topic: its words at about 200 a minute, one minute for each quick check"""
    n = 0
    for l in ls:
        w = len(l.get("intro", "").split()) + sum(len(t.split()) + len(b.split()) for t, b, _ in l["steps"])
        n += -(-w // 200) + 1
    return n


def courses():
    import academy_lessons
    out = []
    for slug, title, blurb, lessons in TOPICS:
        ls = getattr(academy_lessons, lessons)
        out.append((slug, title, blurb, ls, minutes(ls)))
    return out


def lessons_n(n):
    return f"{n} lesson" + ("" if n == 1 else "s")


def topics():
    e = html.escape
    import academy_lessons
    cards = []
    for slug, title, blurb, ls, mins in courses():
        code, level = META[slug]
        slugs = " ".join(l["slug"] for l in ls)
        items = "".join(f'<li><a href="/academy/{e(l["slug"])}/">{e(l["title"])}</a><span class="ac-ok" data-slug="{e(l["slug"])}" hidden>{academy_lessons.UI["ok"]}</span></li>' for l in ls)
        cards.append(
            f'<li class="ac-c" id="c-{e(slug)}" data-level="{level}" data-slugs="{slugs}"><div class="ac-c-top">{cover(slug)}<span class="ac-c-code">{code}</span></div>'
            f'<div class="ac-c-b"><h3><a href="/academy/course/{e(slug)}/">{e(title)}</a></h3><p>{e(blurb)}</p>'
            f'<div class="ac-c-m"><span class="lvl">{level}</span><span>{lessons_n(len(ls))}</span><span>{mins} min</span>{ring()}</div></div>'
            f'<details class="ac-c-d"><summary>Lessons</summary><ol class="ac-ls">{items}</ol></details></li>')
    return '<ul class="ac-c-grid" id="acGrid">' + "".join(cards) + "</ul>"


def paths():
    e = html.escape
    by = {c[0]: c for c in courses()}
    rows = []
    for name, line, keys in PATHS:
        n = sum(len(by[k][3]) for k in keys)
        m = sum(by[k][4] for k in keys)
        rows.append(f'<li><a class="ac-ph" href="#c-{keys[0]}"><b>{e(name)}</b><span>{e(line)}</span><div class="m"><i>{lessons_n(n)}</i><i>{m} min</i></div></a></li>')
    return '<ul class="ph-grid">' + "".join(rows) + "</ul>"


def band():
    cs = courses()
    n = sum(len(c[3]) for c in cs)
    h = max(1, round(sum(c[4] for c in cs) / 60))
    return ('<header class="band ac-band"><p class="kick">Free courses</p><h1>Astro Academy</h1>'
            '<p class="lede">Short courses on rockets, orbits and launches, each with a certificate you can keep.</p>'
            f'<div class="stats"><div><b>{len(cs)}</b> courses</div><div><b>{n}</b> lessons</div><div><b>{h} h</b> of reading</div>'
            '<a class="q" href="#glossary">Glossary</a></div></header>\n')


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
    return ("<div class=\"ac-cont\" id=\"acCont\" hidden>" + ring("ring ac-bigr") + "<div class=\"t\"><small>Continue where you left off</small><strong></strong><span></span></div>"
            "<a class=\"btn pri\" href=\"#\">Continue</a></div>\n"
            "<p class=\"ac-learn\" id=\"acLearn\" hidden></p>\n"
            "<div class=\"ac-saved\" id=\"acSaved\" hidden><h2>Saved for later</h2><ul class=\"nl\"></ul></div>\n"
            "<p class=\"ac-learn ac-fcl\"><a href=\"/academy/flashcards/\">Flashcards: a short round of space words</a></p>\n"
            "<p class=\"ac-learn ac-fcl\"><a href=\"/academy/paths/\">Learning paths: three guided routes</a></p>\n"
            "<p class=\"ac-learn ac-fcl\"><a href=\"/teachers/\">For teachers: printable sheets and answer keys</a></p>\n"
            "<h2>Learning paths</h2>\n" + paths() + "\n"
            "<h2>All courses</h2>\n<div class=\"ac-f\" id=\"acF\" hidden><button type=\"button\" data-f=\"all\" aria-pressed=\"true\">All</button>"
            "<button type=\"button\" data-f=\"Beginner\" aria-pressed=\"false\">Beginner</button><button type=\"button\" data-f=\"Intermediate\" aria-pressed=\"false\">Intermediate</button>"
            "<button type=\"button\" data-f=\"prog\" aria-pressed=\"false\">In progress</button></div>\n" + topics() + "\n"
            "<p class=\"ac-note\">Progress is kept only in this browser.</p>\n"
            # (Phase 17 B3) This day in space sits below the courses: it is filled after the page loads from /thisday.json, and above them it pushed the whole list down 62 to 86 px (layout shift 0.035 on a phone)
            "<p class=\"thisday\" id=\"thisDay\" hidden></p>\n"
            + ("<h2>Next real launch to watch</h2>\n<p>See what you just learned on a real launch.</p>\n" + nxt + "\n" if nxt else "")
            + "<h2 id=\"glossary\">Glossary</h2>\n<p>The words you hear at a launch, in one line each. <a href=\"/academy/glossary/\">See every word the lessons teach, A to Z</a>.</p>\n" + glossary() + "\n" + src)


FINAL_N = 5


def final_picks(ls):
    """the course's final check (Phase 18 C2): FINAL_N questions taken in turn from its lessons' own quick checks (the first question of each
    lesson, then the second, ...), the same on every build, so each is answered by a lesson the course teaches"""
    out = []
    for i in range(FINAL_N * 3):
        l = ls[i % len(ls)]
        qi = i // len(ls)
        if qi < len(l["quiz"]):
            out.append((l, qi))
        if len(out) == FINAL_N:
            break
    return out


def final_check(ts, ls):
    import academy_lessons
    e = html.escape
    qs = []
    for n, (l, qi) in enumerate(final_picks(ls)):
        q, opts, right, why = l["quiz"][qi]
        qs.append(f'<fieldset class="ac-q" data-right="{right}" data-why="{e(why)}"><legend>{e(q)}</legend>'
                  + "".join(f'<label><input type="radio" name="f{n}" value="{oi}"> {e(opts[oi])}</label>' for oi in academy_lessons.shown_order(l["slug"], qi, len(opts)))
                  + '<p class="ac-fb" aria-live="polite"></p></fieldset>')
    return ('<h2 id="final">Final check</h2>\n<p>Five questions from this course\'s lessons. Answer all five right to pass; your certificate waits for it. '
            'Only this browser keeps that you passed.</p>\n'
            f'<form class="ac-quiz ac-final" id="acFinal">{"".join(qs)}<button class="btn pri" type="submit">Check</button>'
            '<p class="ac-pass" id="acFinalOk" hidden>Passed. Your certificate is ready below once every lesson is done.</p></form>\n')


def course_page(ts, ctx, page, dist=None):
    """a course landing page (Phase 11 M3): the facts, the syllabus with checkmarks, what earns the certificate and a preview of it"""
    import academy_lessons
    e = html.escape
    slug, title, blurb, ls, mins = next(c for c in courses() if c[0] == ts)
    code, level = META[ts]
    names = "|".join(l["title"] for l in ls)
    import academy_art
    art = f'<div class="cp-art">{academy_art.scene(ts, True)}</div>'
    head = ('<header class="band ac-band cp">' + art + f'<p class="kick"><a href="/academy/">Astro Academy</a></p><p class="ls-code"><b>{code}</b><span>{level}</span></p>'
            f'<h1>{e(title)}</h1><p class="lede">{e(blurb)}</p>'
            f'<ul class="cp-facts"><li>{lessons_n(len(ls))}</li><li>{mins} min read</li><li>Certificate included</li></ul>'
            f'<div class="cp-go">{ring("ring ac-bigr")}<a class="btn pri" id="cpGo" href="/academy/{e(ls[0]["slug"])}/">Start</a></div></header>\n')
    syl = "".join(
        f'<li><a href="/academy/{e(l["slug"])}/"><b>{e(l["title"])}</b><span>{e(l["intro"])}</span></a><span class="ac-ok" data-slug="{e(l["slug"])}" hidden>{academy_lessons.UI["ok"]}</span></li>'
        for l in ls)
    body = (f'<div id="acCourse" data-key="{e(ts)}" data-slugs="{e(" ".join(l["slug"] for l in ls))}" data-names="{e(names)}" data-topic="{e(title)}">'
            f'<h2>Syllabus</h2>\n<ol class="cp-syl">{syl}</ol>\n' + final_check(ts, ls) + '<h2>Certificate</h2>\n'
            '<div class="cp-cert"><div class="cp-card" aria-hidden="true"><small>Astro Academy</small><b>Certificate</b><span>Passed the final check in</span>'
            f'<strong>{e(title)}</strong></div><div class="cp-ct"><p>Finish every lesson, then pass the final check, to earn it.</p><p>It shows the course and the day. No name, and nothing is sent anywhere.</p>'
            '<div id="acCourseCert"></div></div></div></div>\n')
    ld = {"@context": "https://schema.org", "@type": "Course", "name": title, "description": blurb, "url": SITE + f"academy/course/{ts}/", "courseCode": code,
          "educationalLevel": level, "inLanguage": "en", "isAccessibleForFree": True, "timeRequired": f"PT{mins}M",
          "provider": {"@type": "Organization", "name": "Astro Radar", "url": SITE},
          "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": f"PT{mins}M"},
          "hasPart": [{"@type": "LearningResource", "name": l["title"], "url": SITE + f"academy/{l['slug']}/"} for l in ls]}
    ldh = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n"
    img = None
    if dist is not None:
        card = academy_lessons.share_card({"slug": ls[0]["slug"], "title": title, "intro": blurb}, dist / "academy" / "course" / ts / "share.jpg")
        img = SITE + f"academy/course/{ts}/share.jpg" if card else None
    return page(f"academy/course/{ts}", title, blurb, body, ctx, here="academy", band=head, head='<script src="/academy.js" defer></script>\n' + ldh, script=True, image=img)


# three guided paths (Phase 18 C3): a named order through the courses, with progress from this browser's own finished lessons
GUIDED = (
    ("watcher", "First launch watcher", "From what a launch is to watching one yourself.", ("launch", "countdown", "watch", "sites", "today")),
    ("science", "Space science basics", "The Sun, the Moon, the stars and the sky above you.", ("basics", "sun", "moon", "eclipses", "skywatch", "stars")),
    ("rockets", "How rockets work", "Engines, fuels, stages and the trip to orbit.", ("howrockets", "engines", "fuels", "orbits", "transfer", "landings")),
)


def paths_page(ctx, page):
    """/academy/paths/ (Phase 18 C3): each path is its courses in order with their codes and lesson counts; academy.js fills each path's ring
    and its count of lessons done from radar.lessons (nothing new is kept, nothing is sent)"""
    cs = {c[0]: c for c in courses()}
    out = ['<p class="sub">Three short routes through the Academy. Take the courses in order; your progress stays in this browser.</p>']
    for key, name, line, keys in GUIDED:
        ks = [k for k in keys if k in cs]
        slugs = " ".join(l["slug"] for k in ks for l in cs[k][3])
        n = sum(len(cs[k][3]) for k in ks)
        items = "".join(f'<li><a href="/academy/course/{k}/"><b>{html.escape(META[k][0])}</b> {html.escape(cs[k][1])}</a> <span class="muted">{lessons_n(len(cs[k][3]))}</span></li>' for k in ks)
        out.append(f'<section class="ac-path" id="{key}" data-slugs="{slugs}"><div class="ac-ph">{ring("ring ac-bigr")}<div><h2>{html.escape(name)}</h2><p>{html.escape(line)}</p>'
                   f'<p class="ac-pn" data-n="{n}">{n} lessons</p></div></div><ol class="cp-syl">{items}</ol>'
                   f'<p><a class="btn pri" href="/academy/course/{ks[0]}/">Start this path</a></p></section>')
    return page("academy/paths", "Learning paths", "Three guided routes through Astro Academy: First launch watcher, Space science basics and How rockets work, with your progress.",
                "\n".join(out) + "\n", ctx, here="academy", head='<script src="/academy.js" defer></script>\n', script=True)


def write_all(dist, ctx, page, feed=None):
    """Writes /academy/; returns its URL for the sitemap"""
    out = dist / "academy"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(
        page("academy", "Astro Academy",
             "How rockets and launches work in plain words: the topics, a glossary of launch words (Max Q, MECO, scrub, RTLS) and the next real launch to watch.",
             body(ctx, feed), ctx, here="academy", band=band(), head='<script src="/academy.js" defer></script>\n<script src="/thisday.js" defer></script>\n', script=True), encoding="utf-8")
    urls = [SITE + "academy/"]
    (out / "paths").mkdir(parents=True, exist_ok=True)
    (out / "paths" / "index.html").write_text(paths_page(ctx, page), encoding="utf-8")
    urls.append(SITE + "academy/paths/")
    for ts in META:
        d = out / "course" / ts
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(course_page(ts, ctx, page, out.parent), encoding="utf-8")
        urls.append(SITE + f"academy/course/{ts}/")
    import academy_lessons
    return urls + academy_lessons.write_all(dist, ctx, page, TERMS, feed)
