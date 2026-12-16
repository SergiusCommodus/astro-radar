"""Astro Academy, topic 7: Telescopes (/academy/<slug>/, Spanish from es_site.py). Five lessons of 4 or 5 short steps, a three question quiz and a badge kept only in
this browser. Every fact is on a NASA or ESA page listed under Sources, read on the day in academy_lessons.CHECKED (research and gaps: docs/ACADEMY.md,
docs/research_telescopes.json). Our own words; no hyphens in copy (GN z11 style names are written without them). No pictures are embedded: the diagrams are
line art. x(english, spanish) keeps each string beside its Spanish; the Spanish file is made from ES (`python3 academy_scopes.py --es`)."""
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
HHIST = src("NASA: the history of Hubble", "NASA: la historia de Hubble", "https://science.nasa.gov/mission/hubble/overview/the-history-of-hubble/")
HOV = src("NASA: Hubble overview", "NASA: panorama de Hubble", "https://science.nasa.gov/mission/hubble/overview/")
HUDF = src("NASA: the Hubble Ultra Deep Field", "NASA: el Campo Ultra Profundo de Hubble", "https://science.nasa.gov/asset/hubble/the-hubble-ultra-deep-field/")
WEBB = src("NASA: Webb", "NASA: Webb", "https://science.nasa.gov/mission/webb/")
WMIR = src("NASA: Webb's mirrors", "NASA: los espejos de Webb", "https://science.nasa.gov/mission/webb/webbs-mirrors/")
WTEL = src("NASA: Webb telescope overview", "NASA: panorama del telescopio Webb", "https://science.nasa.gov/mission/webb/science-overview/science-explainers/telescope-overview/")
TIME = src("NASA Hubble: time travel, observing cosmic history", "NASA Hubble: viaje en el tiempo, observar la historia cósmica", "https://science.nasa.gov/mission/hubble/science/science-behind-the-discoveries/time-travel-observing-cosmic-history/")
BACK = src("NASA Webb: how does Webb see back in time?", "NASA Webb: ¿cómo ve Webb hacia atrás en el tiempo?", "https://science.nasa.gov/mission/webb/science-overview/science-explainers/how-does-webb-see-back-in-time/")
UNIV = src("NASA: the universe overview", "NASA: panorama del universo", "https://science.nasa.gov/universe/overview/")
EARLY = src("NASA Webb: the early universe", "NASA Webb: el universo temprano", "https://science.nasa.gov/mission/webb/early-universe/")
Z14 = src("NASA: Webb finds the most distant known galaxy (May 30, 2024)", "NASA: Webb encuentra la galaxia conocida más lejana (30 de mayo de 2024)", "https://science.nasa.gov/blogs/webb/2024/05/30/nasas-james-webb-space-telescope-finds-most-distant-known-galaxy/")
DEEP = src("NASA: Webb's deepest infrared image yet", "NASA: la imagen infrarroja más profunda de Webb hasta ahora", "https://science.nasa.gov/missions/webb/nasas-webb-delivers-deepest-infrared-image-of-universe-yet/")
CHAN = src("NASA: Chandra", "NASA: Chandra", "https://science.nasa.gov/mission/chandra/")
CHAN2 = src("NASA StarChild: Chandra", "NASA StarChild: Chandra", "https://starchild.gsfc.nasa.gov/docs/StarChild/space_level2/chandrasat.html")
EUC = src("ESA: Euclid lifts off", "ESA: despega Euclid", "https://www.esa.int/Science_Exploration/Space_Science/Euclid/ESA_s_Euclid_lifts_off_on_quest_to_unravel_the_cosmic_mystery_of_dark_matter_and_dark_energy")

DIAGRAMS = {
    "telescope-hubble": ('<g data-from="1"><rect x="120" y="120" width="120" height="70" rx="12" ' + S + '/><path d="M240 130 L290 110 V200 L240 180" ' + S + '/></g>'
                         '<g data-from="2"><circle cx="110" cy="155" r="30" ' + S + '/></g><g data-from="3"><path d="M40 260 C120 240 240 240 320 260" class="arc dash" ' + S + '/></g>'),
    "telescope-webb": ('<g data-from="2"><path d="M180 50 l30 17 v34 l-30 17 l-30 -17 v-34z M240 84 l30 17 v34 l-30 17 l-30 -17 v-34z M120 84 l30 17 v34 l-30 17 l-30 -17 v-34z" ' + S + '/></g>'
                       '<g data-from="3"><path d="M90 230 L270 230 L250 270 L110 270Z" ' + S + '/><path d="M100 250 H260" ' + S + '/></g>'),
    "telescope-time": ('<circle cx="60" cy="190" r="18" fill="currentColor" opacity=".3"/><g data-from="1"><path d="M84 190 H330" class="arc" ' + S + '/></g>'
                       '<g data-from="2"><circle cx="130" cy="190" r="6" class="dot"/></g><g data-from="3"><circle cx="200" cy="190" r="6" class="dot"/></g><g data-from="4"><circle cx="300" cy="190" r="6" class="dot"/></g>'),
    "telescope-early": ('<path d="M40 300 H320" stroke="currentColor" stroke-width="2" opacity=".35"/><g data-from="1"><path d="M60 200 C90 120 120 120 150 200 C180 280 210 280 240 200" class="arc" ' + S + '/></g>'
                        '<g data-from="2"><path d="M60 140 C120 100 180 100 240 140 C280 160 300 160 320 140" class="arc dash" ' + S + '/></g><g data-from="4"><circle cx="290" cy="240" r="8" class="dot"/></g>'),
    "telescope-kinds": ('<g data-from="1"><circle cx="80" cy="130" r="30" ' + S + '/><path d="M70 130 H90 M80 120 V140" ' + S + '/></g><g data-from="2"><circle cx="180" cy="130" r="30" ' + S + '/><path d="M165 120 L195 140 M165 140 L195 120" ' + S + '/></g>'
                        '<g data-from="3"><circle cx="280" cy="130" r="30" ' + S + '/><path d="M262 130 C272 112 288 148 298 130" ' + S + '/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "telescope-hubble", "title": x("Hubble", "Hubble"),
     "intro": x("A telescope above the air, with a blurry start and a famous repair.", "Un telescopio sobre el aire, con un comienzo borroso y una famosa reparación."),
     "steps": (
         (x("April 24, 1990", "24 de abril de 1990"), x("Hubble launched aboard Space Shuttle Discovery on mission STS 31. It orbits about 300 miles, 483 kilometres, above the Earth, and its main mirror is 94.5 inches, 2.4 metres, across.", "Hubble se lanzó a bordo del transbordador Discovery en la misión STS 31. Orbita a unas 300 millas, 483 kilómetros, sobre la Tierra, y su espejo principal mide 94,5 pulgadas, 2,4 metros, de ancho."), ()),
         (x("A blurry start", "Un comienzo borroso"), x("Soon after launch astronomers found the mirror edges were ground too flat, by a fraction of a hair's width, so stars had fuzzy halos. A flaw in the pre launch test equipment caused it.", "Poco después del lanzamiento los astrónomos descubrieron que los bordes del espejo estaban pulidos demasiado planos, por una fracción del ancho de un cabello, y las estrellas tenían halos borrosos. La causa fue un defecto en el equipo de pruebas previo al lanzamiento."), ()),
         (x("December 1993: the repair", "Diciembre de 1993: la reparación"), x("Servicing Mission 1 ran from December 2 to 13, 1993. Astronauts installed a new camera, WFPC2, and a corrective optic, COSTAR. The first WFPC2 image, on December 18, was free of the blur.", "La Misión de Servicio 1 duró del 2 al 13 de diciembre de 1993. Los astronautas instalaron una cámara nueva, WFPC2, y una óptica correctora, COSTAR. La primera imagen de WFPC2, el 18 de diciembre, no tenía el desenfoque."), ()),
         (x("What it sees", "Qué ve"), x("Hubble sees ultraviolet, visible and near infrared light, from 115 to 2,500 nanometres. Shuttle crews made five servicing trips to upgrade it.", "Hubble ve luz ultravioleta, visible e infrarroja cercana, de 115 a 2.500 nanómetros. Las tripulaciones del transbordador hicieron cinco viajes de servicio para mejorarlo."), ()),
         (x("The Ultra Deep Field", "El Campo Ultra Profundo"), x("The Hubble Ultra Deep Field shows nearly 10,000 galaxies in one tiny patch of sky. It took 11.3 days of exposure, 800 exposures over 400 orbits, between September 24, 2003 and January 16, 2004.", "El Campo Ultra Profundo de Hubble muestra casi 10.000 galaxias en un diminuto trozo de cielo. Necesitó 11,3 días de exposición, 800 exposiciones en 400 órbitas, entre el 24 de septiembre de 2003 y el 16 de enero de 2004."), ()),
     ),
     "quiz": (
         (x("When did Hubble launch?", "¿Cuándo se lanzó Hubble?"), (x("April 24, 1990", "El 24 de abril de 1990"), x("December 25, 2021", "El 25 de diciembre de 2021"), x("July 20, 1969", "El 20 de julio de 1969")), 0, x("Hubble launched on April 24, 1990 aboard Discovery.", "Hubble se lanzó el 24 de abril de 1990 a bordo del Discovery.")),
         (x("What was wrong with Hubble's mirror?", "¿Qué le pasaba al espejo de Hubble?"), (x("The edges were ground too flat", "Los bordes estaban pulidos demasiado planos"), x("It was cracked during the launch", "Se rajó durante el lanzamiento"), x("It was too small to gather light", "Era demasiado pequeño para captar luz")), 0, x("The edges were too flat by a fraction of a hair's width.", "Los bordes estaban demasiado planos por una fracción del ancho de un cabello.")),
         (x("What did the 1993 mission do?", "¿Qué hizo la misión de 1993?"), (x("Installed a new camera and a corrective optic", "Instaló una cámara nueva y una óptica correctora"), x("Brought Hubble home to Earth for repair", "Trajo el Hubble a la Tierra para repararlo"), x("Replaced the whole mirror with a new one", "Reemplazó todo el espejo por uno nuevo")), 0, x("Astronauts installed WFPC2 and COSTAR, and the blur was gone.", "Los astronautas instalaron WFPC2 y COSTAR, y el desenfoque desapareció.")),
     ),
     "sources": (HHIST, HOV, HUDF), "also": ()},
    {"slug": "telescope-webb", "title": x("The James Webb Space Telescope", "El telescopio espacial James Webb"),
     "intro": x("A telescope that sees heat, kept cold behind a shield and parked a million miles away.", "Un telescopio que ve el calor, mantenido frío tras un escudo y estacionado a un millón de millas."),
     "steps": (
         (x("December 25, 2021", "25 de diciembre de 2021"), x("Webb launched on December 25, 2021 and arrived at the L2 point on January 24, 2022. L2 is about 1.5 million kilometres, 1 million miles, from Earth, on the side away from the Sun.", "Webb se lanzó el 25 de diciembre de 2021 y llegó al punto L2 el 24 de enero de 2022. L2 está a unos 1,5 millones de kilómetros, 1 millón de millas, de la Tierra, del lado opuesto al Sol."), ()),
         (x("A mirror of 18 pieces", "Un espejo de 18 piezas"), x("Webb's main mirror is 6.5 metres across, made of 18 hexagonal segments, each 1.32 metres flat side to flat side. They were aligned after launch to work as one mirror.", "El espejo principal de Webb mide 6,5 metros de ancho y está hecho de 18 segmentos hexagonales, cada uno de 1,32 metros de lado a lado. Se alinearon tras el lanzamiento para funcionar como un solo espejo."), ()),
         (x("Beryllium and gold", "Berilio y oro"), x("The segments are beryllium, strong, light and steady across temperatures, with a gold layer about 100 nanometres thick. Gold reflects infrared light well.", "Los segmentos son de berilio, resistente, ligero y estable ante los cambios de temperatura, con una capa de oro de unos 100 nanómetros de grosor. El oro refleja bien la luz infrarroja."), ()),
         (x("The sunshield", "El parasol"), x("The sunshield has five layers and is about the size of a tennis court, 21.2 by 14.2 metres. It keeps the mirrors and instruments near 40 kelvin, about minus 235 degrees Celsius.", "El parasol tiene cinco capas y mide más o menos lo que una cancha de tenis, 21,2 por 14,2 metros. Mantiene los espejos e instrumentos cerca de 40 kelvin, unos menos 235 grados Celsius."), ()),
         (x("How it differs from Hubble", "En qué se diferencia de Hubble"), x("Webb sees red to mid infrared light, 0.6 to 28.8 micrometres, while Hubble sees mostly near ultraviolet to near infrared. Webb collects about 5.6 times more light, and it is too far for repair visits.", "Webb ve luz roja a infrarroja media, de 0,6 a 28,8 micrómetros, mientras que Hubble ve sobre todo del ultravioleta cercano al infrarrojo cercano. Webb recoge unas 5,6 veces más luz y está demasiado lejos para visitas de reparación."), ()),
     ),
     "quiz": (
         (x("What kind of light does Webb mainly see?", "¿Qué tipo de luz ve sobre todo Webb?"), (x("Infrared", "Infrarroja"), x("Gamma rays", "Rayos gamma"), x("Radio waves only", "Solo ondas de radio")), 0, x("Webb sees red to mid infrared light.", "Webb ve luz roja a infrarroja media.")),
         (x("How many segments make Webb's mirror?", "¿Cuántos segmentos forman el espejo de Webb?"), (x("18", "18"), x("1", "1"), x("180", "180")), 0, x("The main mirror has 18 hexagonal segments.", "El espejo principal tiene 18 segmentos hexagonales.")),
         (x("Why does Webb have a sunshield?", "¿Para qué tiene Webb un parasol?"), (x("To keep the mirrors and instruments very cold", "Para mantener los espejos e instrumentos muy fríos"), x("To make power from sunlight for the craft", "Para generar energía solar para la nave"), x("To keep dust off the mirrors in flight", "Para mantener el polvo fuera de los espejos en vuelo")), 0, x("It keeps them near 40 kelvin so heat does not drown out the infrared signal.", "Los mantiene cerca de 40 kelvin para que el calor no tape la señal infrarroja.")),
     ),
     "sources": (WEBB, WMIR, WTEL), "also": ()},
    {"slug": "telescope-time", "title": x("Looking far is looking back", "Mirar lejos es mirar atrás"),
     "intro": x("Light takes time to arrive, so the farther a telescope looks, the older the light it catches.", "La luz tarda en llegar, así que cuanto más lejos mira un telescopio, más antigua es la luz que recoge."),
     "steps": (
         (x("A light year", "Un año luz"), x("A light year is the distance light travels in one year, nearly 6 trillion miles, 9.5 trillion kilometres. Light moves about 186,000 miles, 299,000 kilometres, every second.", "Un año luz es la distancia que recorre la luz en un año, casi 6 billones de millas, 9,5 billones de kilómetros. La luz viaja unas 186.000 millas, 299.000 kilómetros, cada segundo."), ()),
         (x("The Sun, eight minutes ago", "El Sol, hace ocho minutos"), x("The Sun is about 93 million miles away, so its light takes roughly eight minutes to reach us. The Moon is about 1.3 light seconds away.", "El Sol está a unos 93 millones de millas, así que su luz tarda unos ocho minutos en llegar. La Luna está a unos 1,3 segundos luz."), ()),
         (x("The nearest star", "La estrella más cercana"), x("The nearest star beyond the Sun is over 4 light years away, so we see it as it was about four years ago. The Andromeda Galaxy is about 2.5 million light years away.", "La estrella más cercana después del Sol está a más de 4 años luz, así que la vemos como era hace unos cuatro años. La galaxia de Andrómeda está a unos 2,5 millones de años luz."), ()),
         (x("Records of distance", "Récords de distancia"), x("Hubble's record is the galaxy GN z11, seen as it was 13.4 billion years ago, within about 400 million years of the Big Bang. The universe is about 13.8 billion years old.", "El récord de Hubble es la galaxia GN z11, vista como era hace 13.400 millones de años, a unos 400 millones de años del Big Bang. El universo tiene unos 13.800 millones de años."), ()),
         (x("The oldest light", "La luz más antigua"), x("Around 380,000 years after the Big Bang the universe cooled enough for atoms to form, and light could travel freely for the first time. That light is called the cosmic microwave background.", "Unos 380.000 años después del Big Bang el universo se enfrió lo suficiente para que se formaran átomos, y la luz pudo viajar libremente por primera vez. Esa luz se llama fondo cósmico de microondas."), ()),
     ),
     "quiz": (
         (x("How old is the Sun's light when it reaches us?", "¿Qué antigüedad tiene la luz del Sol cuando nos llega?"), (x("About eight minutes", "Unos ocho minutos"), x("About eight years", "Unos ocho años"), x("It is brand new", "Es recién nacida")), 0, x("The Sun is about 93 million miles away, and light takes about eight minutes.", "El Sol está a unos 93 millones de millas y la luz tarda unos ocho minutos.")),
         (x("What is a light year?", "¿Qué es un año luz?"), (x("A distance, not a time", "Una distancia, no un tiempo"), x("A year of continuous daylight", "Un año de luz de día continua"), x("A kind of very bright star", "Un tipo de estrella muy brillante")), 0, x("It is the distance light travels in one year, nearly 6 trillion miles.", "Es la distancia que recorre la luz en un año, casi 6 billones de millas.")),
         (x("What is the cosmic microwave background?", "¿Qué es el fondo cósmico de microondas?"), (x("The oldest light, from about 380,000 years after the Big Bang", "La luz más antigua, de unos 380.000 años después del Big Bang"), x("The faint glow of the Sun's corona, seen during every eclipse", "El tenue resplandor de la corona del Sol, visto en cada eclipse"), x("Radio noise from human spacecraft and satellites near Earth", "Ruido de radio de naves y satélites humanos cerca de la Tierra")), 0, x("It is the light that first travelled freely when atoms formed.", "Es la luz que viajó libre por primera vez cuando se formaron los átomos.")),
     ),
     "sources": (TIME, BACK, UNIV), "also": ()},
    {"slug": "telescope-early", "title": x("Seeing the early universe", "Ver el universo temprano"),
     "intro": x("The oldest galaxies shine in light that has been stretched to infrared. That is why Webb was built to see it.", "Las galaxias más antiguas brillan con luz que se estiró hasta el infrarrojo. Por eso Webb se construyó para verla."),
     "steps": (
         (x("Light gets stretched", "La luz se estira"), x("Space itself stretches as the universe expands, and light stretches with it toward longer wavelengths. For the most distant objects, visible and ultraviolet light shifts into the near and mid infrared.", "El espacio mismo se estira al expandirse el universo, y la luz se estira con él hacia longitudes de onda más largas. En los objetos más lejanos, la luz visible y ultravioleta pasa al infrarrojo cercano y medio."), ()),
         (x("Beyond Hubble's reach", "Más allá del alcance de Hubble"), x("Webb targets roughly 50 million to 1 billion years after the Big Bang, which Hubble could not reach. Hubble has seen back to about 500 million years.", "Webb apunta a más o menos de 50 millones a 1.000 millones de años después del Big Bang, algo que Hubble no podía alcanzar. Hubble ha visto hasta unos 500 millones de años."), ()),
         (x("July 12, 2022: the first deep field", "12 de julio de 2022: el primer campo profundo"), x("Webb's First Deep Field, of the galaxy cluster SMACS 0723, was released on July 12, 2022. It covers a patch of sky the size of a grain of sand at arm's length, in 12.5 hours of exposure. Light from one galaxy took 13.1 billion years to arrive.", "El Primer Campo Profundo de Webb, del cúmulo de galaxias SMACS 0723, se publicó el 12 de julio de 2022. Cubre un trozo de cielo del tamaño de un grano de arena a la distancia del brazo, en 12,5 horas de exposición. La luz de una galaxia tardó 13.100 millones de años en llegar."), ()),
         (x("A record galaxy", "Una galaxia récord"), x("The galaxy JADES GS z14 0, announced on May 30, 2024, has a redshift of 14.32 and its light left about 290 million years after the Big Bang. It is over 1,600 light years across.", "La galaxia JADES GS z14 0, anunciada el 30 de mayo de 2024, tiene un corrimiento al rojo de 14,32 y su luz salió unos 290 millones de años después del Big Bang. Mide más de 1.600 años luz de ancho."), ()),
         (x("A surprise, and a new record", "Una sorpresa y un nuevo récord"), x("That galaxy shows oxygen and some dust, a surprise so early, which suggests earlier generations of massive stars had already lived and died. In June 2025 the galaxy MoM z14 was confirmed at redshift 14.44, about 280 million years after the Big Bang.", "Esa galaxia muestra oxígeno y algo de polvo, una sorpresa tan temprano, lo que sugiere que generaciones anteriores de estrellas masivas ya habían vivido y muerto. En junio de 2025 se confirmó la galaxia MoM z14 con un corrimiento al rojo de 14,44, unos 280 millones de años después del Big Bang."), ()),
     ),
     "quiz": (
         (x("Why does distant light look infrared?", "¿Por qué la luz lejana se ve infrarroja?"), (x("The expanding universe stretches it", "El universo en expansión la estira"), x("The stars there are all very cold and dim", "Las estrellas de allí son todas muy frías y tenues"), x("It is filtered by dust near Earth only", "Solo lo filtra el polvo cerca de la Tierra")), 0, x("Light stretches toward longer wavelengths as space expands.", "La luz se estira hacia longitudes de onda más largas al expandirse el espacio.")),
         (x("When was Webb's First Deep Field released?", "¿Cuándo se publicó el Primer Campo Profundo de Webb?"), (x("July 12, 2022", "El 12 de julio de 2022"), x("April 24, 1990", "El 24 de abril de 1990"), x("May 30, 2024", "El 30 de mayo de 2024")), 0, x("NASA released it on July 12, 2022.", "La NASA lo publicó el 12 de julio de 2022.")),
         (x("What surprised scientists about JADES GS z14 0?", "¿Qué sorprendió a los científicos de JADES GS z14 0?"), (x("It already shows oxygen and some dust", "Ya muestra oxígeno y algo de polvo"), x("It is nearby, in our own Milky Way", "Está cerca, en nuestra propia Vía Láctea"), x("It is a single star smaller than the Sun", "Es una sola estrella más pequeña que el Sol")), 0, x("That suggests earlier stars had already lived and died.", "Eso sugiere que estrellas anteriores ya habían vivido y muerto.")),
     ),
     "sources": (EARLY, Z14, DEEP), "also": ()},
    {"slug": "telescope-kinds", "title": x("Different light, different telescopes", "Luz distinta, telescopios distintos"),
     "intro": x("Each kind of light shows something different, so space has a telescope for each.", "Cada tipo de luz muestra algo distinto, así que el espacio tiene un telescopio para cada una."),
     "steps": (
         (x("Hubble: visible light", "Hubble: luz visible"), x("Hubble sees ultraviolet, visible and near infrared light, and orbits about 300 miles above the Earth.", "Hubble ve luz ultravioleta, visible e infrarroja cercana, y orbita a unas 300 millas sobre la Tierra."), ()),
         (x("Webb: infrared", "Webb: infrarroja"), x("Webb sees red to mid infrared light, from a point about 1.5 million kilometres away, and sees the early universe stretched into infrared.", "Webb ve luz roja a infrarroja media, desde un punto a unos 1,5 millones de kilómetros, y ve el universo temprano estirado hacia el infrarrojo."), ()),
         (x("Chandra: X rays", "Chandra: rayos X"), x("Chandra launched on July 23, 1999 and is described as the world's most powerful X ray telescope. Its orbit takes it more than 138,000 kilometres from Earth, and one orbit takes 64 hours 18 minutes. It studies objects such as supernovae and black holes.", "Chandra se lanzó el 23 de julio de 1999 y se describe como el telescopio de rayos X más potente del mundo. Su órbita lo lleva a más de 138.000 kilómetros de la Tierra, y una órbita dura 64 horas 18 minutos. Estudia objetos como supernovas y agujeros negros."), ()),
         (x("Euclid: a map of dark matter", "Euclid: un mapa de la materia oscura"), x("ESA's Euclid launched on July 1, 2023 on a Falcon 9 from Florida. It will photograph billions of galaxies out to 10 billion light years, in visible and infrared light, to make a three dimensional map.", "El Euclid de la ESA se lanzó el 1 de julio de 2023 en un Falcon 9 desde Florida. Fotografiará miles de millones de galaxias hasta 10.000 millones de años luz, en luz visible e infrarroja, para hacer un mapa tridimensional."), ()),
     ),
     "quiz": (
         (x("Which telescope studies X rays?", "¿Qué telescopio estudia los rayos X?"), (x("Chandra", "Chandra"), x("Hubble", "Hubble"), x("Euclid", "Euclid")), 0, x("Chandra is described as the world's most powerful X ray telescope.", "Chandra se describe como el telescopio de rayos X más potente del mundo.")),
         (x("What will Euclid make?", "¿Qué hará Euclid?"), (x("A three dimensional map of galaxies", "Un mapa tridimensional de galaxias"), x("A weather forecast for distant planets", "Un pronóstico del tiempo para planetas lejanos"), x("A close up map of the Moon's surface", "Un mapa cercano de la superficie de la Luna")), 0, x("It will photograph billions of galaxies for a three dimensional map.", "Fotografiará miles de millones de galaxias para un mapa tridimensional.")),
         (x("Why have several telescopes?", "¿Por qué tener varios telescopios?"), (x("Each kind of light shows something different", "Cada tipo de luz muestra algo distinto"), x("They all show exactly the same things in space", "Todos muestran exactamente lo mismo del espacio"), x("To save money by sharing the same mirror", "Para ahorrar dinero compartiendo el mismo espejo")), 0, x("X ray, visible and infrared light each reveal different things.", "La luz de rayos X, visible e infrarroja revelan cosas distintas.")),
     ),
     "sources": (HOV, WEBB, CHAN, CHAN2, EUC), "also": ()},
)

ES["Hubble, Webb, how far light shows the past, the early universe, and telescopes for other kinds of light."] = "Hubble, Webb, cómo la luz lejana muestra el pasado, el universo temprano y telescopios para otros tipos de luz."
UI_ES = {"Telescopes": "Telescopios"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Telescopes lessons (academy_scopes.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-scopes.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
