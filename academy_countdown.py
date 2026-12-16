"""Astro Academy, topic 18: Reading a launch countdown (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA page (and one NASA hosted press kit), named under Sources and read on the day in docs/research_countdown.json (gaps in
docs/ACADEMY.md): no ESA, JAXA or other provider page was read, no page uses the words T plus, the weather rules are a 2008 shuttle era document and give no numbers here, and
the Kennedy Space Center Visitor Complex's definition of a scrub is left out because it is not a NASA page. Our own words; no hyphens in copy. x(english, spanish) keeps its
Spanish; the Spanish file is made from ES (`python3 academy_countdown.py --es`)."""
import json
import pathlib
import sys

ES = {}


def x(en, es):
    ES[en] = es
    return en


def src(en, es, url):
    ES[en] = es
    return (en, url)


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
A1 = src("NASA: Artemis I launch countdown 101", "NASA: la cuenta regresiva del lanzamiento del Artemis I, lo básico", "https://www.nasa.gov/missions/artemis/orion/artemis-i-launch-countdown-101/")
A2C = src("NASA: Artemis II launch countdown", "NASA: la cuenta regresiva del lanzamiento del Artemis II", "https://www.nasa.gov/general/nasa-releases-artemis-ii-moon-mission-launch-countdown/")
WDR = src("NASA blog: countdown begins for the Artemis II wet dress rehearsal", "Blog de la NASA: comienza la cuenta regresiva del ensayo general del Artemis II", "https://www.nasa.gov/blogs/missions/2026/01/31/countdown-begins-for-artemis-ii-wet-dress-rehearsal/")
A2D = src("NASA blog: Artemis II launch day updates", "Blog de la NASA: novedades del día de lanzamiento del Artemis II", "https://www.nasa.gov/blogs/missions/2026/04/01/live-artemis-ii-launch-day-updates/")
A2K = src("NASA: Artemis II press kit", "NASA: dossier de prensa del Artemis II", "https://www.nasa.gov/artemis-ii-press-kit/")
ICE = src("NASA Science blog: T minus 4 minutes and holding", "Blog de NASA Science: T menos 4 minutos y en espera", "https://science.nasa.gov/blogs/icesat-2/2018/09/15/t-minus-4-minutes-and-holding/")
CRS7 = src("NASA: SpaceX CRS 7 mission press kit", "NASA: dossier de prensa de la misión CRS 7 de SpaceX", "https://www.nasa.gov/wp-content/uploads/2018/07/spacex_nasa_crs-7_presskit.pdf")
C10S = src("NASA blog: Crew 10 scrubbed due to a ground system issue", "Blog de la NASA: la Crew 10 se suspende por un problema del sistema de tierra", "https://www.nasa.gov/blogs/commercialcrew/2025/03/12/nasas-spacex-crew-10-scrubbed-due-to-ground-system-issue/")
C12 = src("NASA blog: Crew 12 launch date adjusted for weather", "Blog de la NASA: se ajusta la fecha de la Crew 12 por el clima", "https://www.nasa.gov/blogs/spacestation/2026/02/09/nasa-spacex-adjust-crew-12-launch-date-due-to-weather/")
C6 = src("NASA blog: CRS 6 launch scrubbed due to a weather violation", "Blog de la NASA: se suspende el lanzamiento de CRS 6 por una violación de las reglas del clima", "https://www.nasa.gov/blogs/spacestation/2015/04/13/spacex-launch-scrubbed-due-to-weather-violation/")
C10M = src("NASA blog: Crew 10 launch day milestones", "Blog de la NASA: hitos del día de lanzamiento de la Crew 10", "https://www.nasa.gov/blogs/commercialcrew/2025/03/12/nasas-spacex-crew-10-launch-day-milestones/")
C5 = src("NASA blog: Crew 5 launch less than two hours away", "Blog de la NASA: el lanzamiento de la Crew 5 a menos de dos horas", "https://www.nasa.gov/blogs/crew-5/2022/10/05/nasas-spacex-crew-5-launch-less-than-two-hours-away/")
CH14 = src("NASA: Chapter 14, Launch (Basics of Space Flight)", "NASA: Capítulo 14, Lanzamiento (Fundamentos del vuelo espacial)", "https://science.nasa.gov/learn/basics-of-space-flight/chapter14-1/")
CTS = src("NASA: ISS crew transportation requirements document", "NASA: documento de requisitos de transporte de tripulaciones a la ISS", "https://ntrs.nasa.gov/api/citations/20170001943/downloads/20170001943.pdf")

DIAGRAMS = {
    "count-clock": ('<circle cx="180" cy="170" r="110" ' + S + '/><g data-from="1"><path d="M180 70 V170 L240 206" ' + S + '/></g><g data-from="2"><path d="M70 170 H90 M270 170 H290 M180 280 V260" class="arc" ' + S + '/></g>'
                    '<g data-from="3"><rect x="150" y="52" width="10" height="26" rx="2" class="dot"/><rect x="170" y="52" width="10" height="26" rx="2" class="dot"/></g><g data-from="4"><path d="M60 320 H300" ' + S + '/></g>'
                    '<g data-from="5"><circle cx="300" cy="320" r="7" class="dot"/></g>'),
    "count-holds": ('<path d="M40 190 H120 M150 190 H320" ' + S + '/><g data-from="1"><rect x="120" y="170" width="10" height="40" rx="2" class="dot"/><rect x="136" y="170" width="10" height="40" rx="2" class="dot"/></g>'
                    '<g data-from="2"><path d="M250 120 L290 160 M290 120 L250 160" ' + S + '/></g><g data-from="3"><path d="M100 262 C140 230 220 230 260 262" class="arc" ' + S + '/><path d="M250 250 l12 12 l-16 4" ' + S + '/></g>'
                    '<g data-from="4"><circle cx="70" cy="110" r="22" ' + S + '/><path d="M70 98 V110 L80 116" ' + S + '/></g>'),
    "count-poll": ('<g data-from="1"><circle cx="70" cy="170" r="16" ' + S + '/><circle cx="125" cy="170" r="16" ' + S + '/><circle cx="180" cy="170" r="16" ' + S + '/><circle cx="235" cy="170" r="16" ' + S + '/><circle cx="290" cy="170" r="16" ' + S + '/></g>'
                   '<g data-from="2"><circle cx="70" cy="170" r="8" class="dot"/><circle cx="125" cy="170" r="8" class="dot"/></g><g data-from="3"><circle cx="180" cy="170" r="8" class="dot"/><circle cx="235" cy="170" r="8" class="dot"/></g>'
                   '<g data-from="4"><circle cx="290" cy="170" r="8" class="dot"/></g><g data-from="5"><path d="M60 250 H300" ' + S + '/><path d="M300 250 V226" ' + S + '/></g>'),
    "count-window": ('<path d="M40 220 H320" ' + S + '/><g data-from="1"><rect x="110" y="190" width="150" height="30" rx="4" class="arc" ' + S + '/></g><g data-from="2"><path d="M110 190 V150 M260 190 V150" ' + S + '/><path d="M110 160 H260" class="arc dash" ' + S + '/></g>'
                     '<g data-from="3"><circle cx="110" cy="205" r="7" class="dot"/></g><g data-from="4"><path d="M110 250 H196" class="arc" ' + S + '/></g><g data-from="5"><path d="M60 80 C100 60 140 60 180 80 M60 100 C100 80 140 80 180 100" class="arc" ' + S + '/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("count-clock", x("What T minus means", "Qué significa T menos"),
       x("The countdown clock counts events, not the time on the wall, and it stops when the team holds.", "El reloj de la cuenta regresiva cuenta eventos, no la hora de la pared, y se detiene cuando el equipo hace una pausa."),
       ((x("Two clocks", "Dos relojes"), x("NASA's L minus clock tells viewers how far away liftoff is, in hours and minutes. T minus is a sequence of events written into the countdown, so it is not the same as the time on the wall clock.", "El reloj L menos de la NASA dice cuánto falta para el despegue, en horas y minutos. T menos es una secuencia de eventos escrita en la cuenta regresiva, así que no es lo mismo que la hora del reloj de pared."), ()),
        (x("Planned holds", "Pausas planeadas"), x("Planned holds stop the countdown clock on purpose. The L minus time keeps moving while the T minus time waits.", "Las pausas planeadas detienen el reloj de la cuenta regresiva a propósito. El tiempo L menos sigue avanzando mientras el T menos espera."), ()),
        (x("Why holds are built in", "Por qué hay pausas incluidas"), x("NASA says built in holds let the team aim for a precise launch window and have spare time for tasks without changing the overall schedule. Artemis II's published countdown lists a built in 30 minute hold that starts at L minus 40 minutes.", "La NASA dice que las pausas incluidas permiten al equipo apuntar a una ventana de lanzamiento precisa y tener tiempo de sobra para tareas sin cambiar el calendario general. La cuenta regresiva publicada del Artemis II tiene una pausa incluida de 30 minutos que empieza en L menos 40 minutos."), ()),
        (x("A late hold", "Una pausa tardía"), x("A planned hold can come very late. ICESat 2's countdown paused for 10 minutes at T minus 4 minutes, the final planned hold of that countdown.", "Una pausa planeada puede llegar muy tarde. La cuenta regresiva de ICESat 2 se detuvo 10 minutos en T menos 4 minutos, la última pausa planeada de esa cuenta."), ()),
        (x("Zero and after", "Cero y después"), x("T zero is liftoff. NASA's CRS 7 press kit says a Falcon 9 lifts off at T zero and its terminal countdown begins at T minus 10 minutes. After liftoff NASA writes the time as elapsed time since liftoff.", "T cero es el despegue. El dossier de prensa de CRS 7 de la NASA dice que un Falcon 9 despega en T cero y que su cuenta final comienza en T menos 10 minutos. Después del despegue la NASA escribe la hora como tiempo transcurrido desde el despegue."), ())),
       ((x("What does the L minus clock show?", "¿Qué muestra el reloj L menos?"), (x("How far away liftoff is, in hours and minutes", "Cuánto falta para el despegue, en horas y minutos"), x("The time since the rocket was built", "El tiempo desde que se construyó el cohete"), x("The weather forecast", "El pronóstico del clima")), 0, x("NASA says it tells viewers how far away liftoff is.", "La NASA dice que dice a los espectadores cuánto falta para el despegue.")),
        (x("During a planned hold, which clock keeps moving?", "Durante una pausa planeada, ¿qué reloj sigue avanzando?"), (x("L minus", "L menos"), x("T minus", "T menos"), x("Neither", "Ninguno")), 0, x("NASA says L minus keeps moving while T minus waits.", "La NASA dice que L menos sigue avanzando mientras T menos espera.")),
        (x("When does a Falcon 9 lift off, per NASA's CRS 7 press kit?", "¿Cuándo despega un Falcon 9, según el dossier de CRS 7 de la NASA?"), (x("At T zero", "En T cero"), x("At T minus 10 minutes", "En T menos 10 minutos"), x("At L minus 40 minutes", "En L menos 40 minutos")), 0, x("The press kit says it lifts off at T zero.", "El dossier de prensa dice que despega en T cero."))),
       (A1, WDR, A2C, ICE, CRS7, A2K)),
    _l("count-holds", x("Holds and scrubs", "Pausas y suspensiones"),
       x("A hold stops the clock, a scrub ends the attempt for the day, and both have reasons you can read.", "Una pausa detiene el reloj, una suspensión termina el intento del día, y ambas tienen razones que puedes leer."),
       ((x("A short hold", "Una pausa corta"), x("In Artemis countdowns the team may hold up to 3 minutes late in the count. A longer hold sends the clock back to T minus 10 minutes.", "En las cuentas regresivas del Artemis el equipo puede hacer una pausa de hasta 3 minutos al final de la cuenta. Una pausa más larga devuelve el reloj a T menos 10 minutos."), ()),
        (x("When the computer is in charge", "Cuando manda la computadora"), x("Once the automated launch sequencer has control, any problem that stops the countdown ends that day's attempt.", "Cuando el secuenciador automático de lanzamiento toma el control, cualquier problema que detenga la cuenta regresiva termina el intento de ese día."), ()),
        (x("A ground problem", "Un problema en tierra"), x("NASA's Crew 10 launch was called off for a ground equipment problem, a hydraulic issue with a clamp arm, not for weather. The crew had already left Dragon, and NASA gave the next try as the following evening, pending review.", "El lanzamiento de la Crew 10 de la NASA se suspendió por un problema del equipo de tierra, un fallo hidráulico en un brazo de sujeción, y no por el clima. La tripulación ya había salido de la Dragon, y la NASA dio como siguiente intento la tarde siguiente, a la espera de una revisión."), ()),
        (x("Weather", "El clima"), x("Crew 12 was waved off for forecast weather along Dragon's flight path, not just at the pad, and retargeted for the next morning. In 2015 NASA said the CRS 6 launch was postponed because weather broke the launch rules, with a retry the next day.", "La Crew 12 se pospuso por el clima pronosticado a lo largo de la ruta de vuelo de la Dragon, no solo en la plataforma, y se reprogramó para la mañana siguiente. En 2015 la NASA dijo que el lanzamiento de CRS 6 se pospuso porque el clima incumplía las reglas de lanzamiento, con un nuevo intento al día siguiente."), ()),
        (x("Missing the second", "Perder el segundo"), x("NASA's CRS 7 press kit says that for a rocket with an instantaneous window, missing the second means trying another day.", "El dossier de prensa de CRS 7 de la NASA dice que, para un cohete con ventana instantánea, perder el segundo significa intentarlo otro día."), ())),
       ((x("What happens if a hold in an Artemis countdown runs longer than 3 minutes?", "¿Qué pasa si una pausa en una cuenta del Artemis dura más de 3 minutos?"), (x("The clock goes back to T minus 10 minutes", "El reloj vuelve a T menos 10 minutos"), x("The rocket launches anyway", "El cohete despega de todos modos"), x("The countdown ends for good", "La cuenta termina para siempre")), 0, x("NASA says a longer hold sends the clock back to T minus 10 minutes.", "La NASA dice que una pausa más larga devuelve el reloj a T menos 10 minutos.")),
        (x("Why was Crew 10 called off?", "¿Por qué se suspendió la Crew 10?"), (x("A ground equipment problem", "Un problema del equipo de tierra"), x("Bad weather", "El mal clima"), x("A crew member declined", "Un tripulante se negó")), 0, x("NASA says a hydraulic issue with a clamp arm, not weather.", "La NASA dice que un fallo hidráulico en un brazo de sujeción, no el clima.")),
        (x("For a rocket with an instantaneous window, what does missing the second mean?", "Para un cohete con ventana instantánea, ¿qué significa perder el segundo?"), (x("Trying another day", "Intentarlo otro día"), x("Trying again in a minute", "Intentarlo de nuevo en un minuto"), x("Nothing at all", "Nada")), 0, x("NASA's press kit says it means trying another day.", "El dossier de prensa de la NASA dice que significa intentarlo otro día."))),
       (A1, C10S, C12, C6, CRS7, A2D)),
    _l("count-poll", x("The go or no go poll", "La consulta de adelante o no adelante"),
       x("Before the last minutes, the launch director asks each team for a clear go.", "Antes de los últimos minutos, el director de lanzamiento pide a cada equipo un adelante claro."),
       ((x("The poll", "La consulta"), x("In Artemis countdowns the launch director polls the team about 17 minutes before liftoff. The poll must come out go before the team enters the final 10 minutes of the count.", "En las cuentas regresivas del Artemis el director de lanzamiento consulta al equipo unos 17 minutos antes del despegue. La consulta debe salir adelante antes de que el equipo entre en los últimos 10 minutos de la cuenta."), ()),
        (x("A crew flight", "Un vuelo con tripulación"), x("On a Crew Dragon flight the SpaceX launch director polls NASA and SpaceX mission managers about 45 minutes before liftoff.", "En un vuelo de Crew Dragon, el director de lanzamiento de SpaceX consulta a los jefes de misión de la NASA y de SpaceX unos 45 minutos antes del despegue."), ()),
        (x("More than one check", "Más de una verificación"), x("Crew 10's launch day list shows two separate go checks by the SpaceX launch director: one for propellant load and a later one for launch.", "La lista del día de lanzamiento de la Crew 10 muestra dos verificaciones de adelante del director de lanzamiento de SpaceX: una para la carga de propergol y otra, más tarde, para el lanzamiento."), ()),
        (x("The final go", "El último adelante"), x("For a Falcon 9 cargo launch, NASA's press kit says the launch director polls Mission Control in Hawthorne and the launch team at Cape Canaveral, then gives the final go at T minus 2 minutes 30 seconds.", "Para un lanzamiento de carga de Falcon 9, el dossier de prensa de la NASA dice que el director de lanzamiento consulta al Control de Misión en Hawthorne y al equipo de lanzamiento en Cabo Cañaveral, y luego da el adelante final en T menos 2 minutos 30 segundos."), ()),
        (x("The range has a vote", "El campo de tiro también opina"), x("At T minus 2 minutes the Air Force Range Control Officer confirms the launch area is physically safe and gives the final range status. On Artemis II day the Eastern Range could not confirm its flight termination system, and NASA said that meant no go until it was fixed.", "En T menos 2 minutos el Oficial de Control del Campo de la Fuerza Aérea confirma que el área de lanzamiento es físicamente segura y da el estado final del campo. El día del Artemis II el Campo del Este no pudo confirmar su sistema de terminación de vuelo, y la NASA dijo que eso significaba no adelante hasta repararlo."), ())),
       ((x("About when does the launch director poll the Artemis team?", "¿Más o menos cuándo consulta el director de lanzamiento al equipo del Artemis?"), (x("About 17 minutes before liftoff", "Unos 17 minutos antes del despegue"), x("Right after liftoff, once the rocket is climbing", "Justo después del despegue, cuando el cohete ya sube"), x("The day before, during the evening briefing", "El día anterior, durante la reunión de la tarde")), 0, x("NASA's published countdown puts it about 17 minutes before liftoff.", "La cuenta regresiva publicada por la NASA la pone unos 17 minutos antes del despegue.")),
        (x("Who confirms the launch area is physically safe at T minus 2 minutes?", "¿Quién confirma que el área de lanzamiento es segura en T menos 2 minutos?"), (x("The Range Control Officer", "El Oficial de Control del Campo"), x("The weather forecaster", "El meteorólogo"), x("The crew", "La tripulación")), 0, x("NASA's press kit says the Range Control Officer does.", "El dossier de prensa de la NASA dice que lo hace el Oficial de Control del Campo.")),
        (x("What did the Eastern Range say it could not confirm on Artemis II day?", "¿Qué no pudo confirmar el Campo del Este el día del Artemis II?"), (x("Its flight termination system", "Su sistema de terminación de vuelo"), x("The date of the launch itself", "La fecha del propio lanzamiento"), x("The names on the crew list", "Los nombres de la lista de la tripulación")), 0, x("NASA said that meant no go until it was fixed.", "La NASA dijo que eso significaba no adelante hasta repararlo."))),
       (A2C, A2D, C5, C10M, CRS7)),
    _l("count-window", x("Launch windows and what a hold means for viewers", "Ventanas de lanzamiento y qué significa una pausa para quien mira"),
       x("A window is the span of time a rocket can go, and it explains why a launch can wait or slip.", "Una ventana es el lapso en que un cohete puede despegar, y explica por qué un lanzamiento puede esperar o retrasarse."),
       ((x("What a window is", "Qué es una ventana"), x("NASA defines a launch window as the span of time in which a launch may happen while meeting safety and mission limits. It can be limited to certain hours of the day to use Earth's rotation.", "La NASA define una ventana de lanzamiento como el lapso en que puede ocurrir un lanzamiento cumpliendo los límites de seguridad y de la misión. Puede limitarse a ciertas horas del día para aprovechar la rotación de la Tierra."), ()),
        (x("Weeks for another planet", "Semanas para otro planeta"), x("For a trip to another planet the window is set by where Earth is in its orbit and lasts weeks rather than hours.", "Para un viaje a otro planeta la ventana la fija el punto de la órbita en que está la Tierra y dura semanas en lugar de horas."), ()),
        (x("The space station moves it", "La estación espacial la mueve"), x("A NASA requirements document says the station passes in line with the Eastern Range about every 23 hours 36 minutes, so the launch time to the station moves about 24 minutes each day.", "Un documento de requisitos de la NASA dice que la estación pasa alineada con el Campo del Este más o menos cada 23 horas 36 minutos, así que la hora de lanzamiento hacia la estación se mueve unos 24 minutos cada día."), ()),
        (x("Open and instantaneous", "Abierta e instantánea"), x("An instantaneous window means everything is timed to the exact second of liftoff. Artemis II had an open window of two hours, and the countdown can hold late in the count for as long as the window lasts.", "Una ventana instantánea significa que todo se calcula para el segundo exacto del despegue. El Artemis II tuvo una ventana abierta de dos horas, y la cuenta regresiva puede esperar al final mientras dure la ventana."), ()),
        (x("What it means for you", "Qué significa para ti"), x("A hold can last far beyond a few minutes: in Artemis countdowns the team can sit at T minus 6 minutes for as long as the window allows. On Artemis II day forecasters named the cumulus cloud rule, the flight through precipitation rule and ground winds as the main weather concerns.", "Una pausa puede durar mucho más que unos minutos: en las cuentas regresivas del Artemis el equipo puede esperar en T menos 6 minutos mientras lo permita la ventana. El día del Artemis II los meteorólogos nombraron la regla de nubes cúmulos, la regla de vuelo a través de precipitación y los vientos en tierra como las principales preocupaciones del clima."), ())),
       ((x("How long did Artemis II's open window last?", "¿Cuánto duró la ventana abierta del Artemis II?"), (x("Two hours", "Dos horas"), x("Two seconds", "Dos segundos"), x("Two weeks", "Dos semanas")), 0, x("NASA's launch day blog says two hours.", "El blog del día de lanzamiento de la NASA dice dos horas.")),
        (x("Why does a launch to the station move about 24 minutes a day?", "¿Por qué un lanzamiento hacia la estación se mueve unos 24 minutos al día?"), (x("The station passes in line with the range about every 23 hours 36 minutes", "La estación pasa alineada con el campo más o menos cada 23 horas 36 minutos"), x("The rocket gets slower", "El cohete se hace más lento"), x("Tides change", "Cambian las mareas")), 0, x("A NASA requirements document gives that 23 hours 36 minutes figure.", "Un documento de requisitos de la NASA da esa cifra de 23 horas 36 minutos.")),
        (x("How long does a window to another planet last, per NASA?", "¿Cuánto dura una ventana hacia otro planeta, según la NASA?"), (x("Weeks rather than hours", "Semanas en lugar de horas"), x("Exactly one second, set by the rocket maker", "Exactamente un segundo, fijado por el fabricante del cohete"), x("One minute, the same as any other launch", "Un minuto, igual que cualquier otro lanzamiento")), 0, x("NASA says weeks rather than hours.", "La NASA dice que semanas en lugar de horas."))),
       (CH14, CTS, A2C, A2D, CRS7)),
)

ES["What T minus means, holds and scrubs, the go or no go poll and launch windows, in the words of NASA."] = "Qué significa T menos, las pausas y suspensiones, la consulta de adelante o no adelante y las ventanas de lanzamiento, con las palabras de la NASA."
UI_ES = {"Reading a launch countdown": "Leer una cuenta regresiva de lanzamiento"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Reading a launch countdown lessons (academy_countdown.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-countdown.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
