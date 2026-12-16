"""Astro Academy, topic 11: Space weather and the aurora (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge
kept only in this browser. Every fact is NOAA Space Weather Prediction Center's (spaceweather.gov), from the page named under Sources and read on the day in docs/research_weather.json (gaps in docs/ACADEMY.md): no NASA or ESA page was read. Our own words; no hyphens in copy. x(english, spanish) keeps each string beside
its Spanish; the Spanish file is made from ES (`python3 academy_weather.py --es`)."""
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
BASE = "https://www.spaceweather.gov/"
SW = src("NOAA: solar wind", "NOAA: el viento solar", BASE + "phenomena/solar-wind")
SP = src("NOAA: sunspots and the solar cycle", "NOAA: manchas solares y el ciclo solar", BASE + "phenomena/sunspotssolar-cycle")
FL = src("NOAA: solar flares and radio blackouts", "NOAA: erupciones solares y apagones de radio", BASE + "phenomena/solar-flares-radio-blackouts")
CM = src("NOAA: coronal mass ejections", "NOAA: eyecciones de masa coronal", BASE + "phenomena/coronal-mass-ejections")
AU = src("NOAA: aurora", "NOAA: auroras", BASE + "phenomena/aurora")
KP = src("NOAA: the planetary K index", "NOAA: el índice K planetario", BASE + "products/planetary-k-index")
SC = src("NOAA: the space weather scales", "NOAA: las escalas del clima espacial", BASE + "noaa-scales-explanation")
GM = src("NOAA: geomagnetic storms", "NOAA: tormentas geomagnéticas", BASE + "phenomena/geomagnetic-storms")
IM = src("NOAA: space weather impacts", "NOAA: efectos del clima espacial", BASE + "impacts")

DIAGRAMS = {
    "weather-sun": ('<circle cx="110" cy="210" r="44" ' + S + '/><g data-from="1"><path d="M170 190 H320 M170 210 H340 M170 230 H320" ' + S + '/></g>'
                    '<g data-from="2"><circle cx="230" cy="190" r="3" ' + S + '/><circle cx="270" cy="210" r="3" ' + S + '/><circle cx="300" cy="230" r="3" ' + S + '/></g><g data-from="5"><circle cx="96" cy="200" r="6" ' + S + '/><circle cx="124" cy="222" r="4" ' + S + '/></g>'),
    "weather-flares": ('<circle cx="110" cy="220" r="44" ' + S + '/><g data-from="1"><path d="M146 190 L180 160 L170 196" ' + S + '/></g><g data-from="2"><path d="M190 180 H340" ' + S + '/></g>'
                       '<g data-from="3"><path d="M70 300 H320" ' + S + '/><path d="M90 300 V280 M130 300 V270 M170 300 V250 M210 300 V220 M250 300 V180" ' + S + '/></g><g data-from="4"><path d="M170 130 C230 110 280 120 330 100" class="arc" ' + S + '/></g>'),
    "weather-aurora": ('<circle cx="190" cy="230" r="70" ' + S + '/><g data-from="1"><path d="M110 120 C130 100 150 100 170 120 M200 110 C220 90 250 90 270 116" class="arc" ' + S + '/></g>'
                       '<g data-from="3"><ellipse cx="190" cy="168" rx="46" ry="12" ' + S + '/></g><g data-from="5"><path d="M70 300 H310 M70 300 V282 M150 300 V270 M230 300 V250 M310 300 V230" ' + S + '/></g>'),
    "weather-effects": ('<g data-from="1"><rect x="70" y="140" width="70" height="46" rx="6" ' + S + '/><rect x="160" y="140" width="70" height="46" rx="6" ' + S + '/><rect x="250" y="140" width="70" height="46" rx="6" ' + S + '/></g>'
                        '<g data-from="2"><path d="M100 220 L120 250 L100 280" ' + S + '/></g><g data-from="4"><circle cx="190" cy="262" r="20" ' + S + '/><path d="M190 242 V232" ' + S + '/></g><g data-from="5"><path d="M260 236 L290 262 L260 288" ' + S + '/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "weather-sun", "title": x("The Sun and the solar wind", "El Sol y el viento solar"),
     "intro": x("The Sun sends out a constant stream of charged particles, and its sunspots rise and fall in a cycle of about 11 years.", "El Sol lanza una corriente constante de partículas cargadas, y sus manchas suben y bajan en un ciclo de unos 11 años."),
     "steps": (
         (x("The solar wind", "El viento solar"), x("NOAA says the Sun continuously blows a stream of material outward, and that stream carries the Sun's magnetic field along with it.", "La NOAA dice que el Sol lanza sin parar una corriente de material hacia afuera, y esa corriente lleva consigo el campo magnético del Sol."), ()),
         (x("What it is made of", "De qué está hecho"), x("The wind is mostly protons and electrons in a hot, electrically charged state called a plasma.", "El viento es sobre todo protones y electrones en un estado caliente y con carga eléctrica llamado plasma."), ()),
         (x("Fast and slow wind", "Viento rápido y lento"), x("Fast wind from coronal holes moves at 500 to 800 kilometers per second. Near the plane where Earth orbits, the usual slow wind is about 400 kilometers per second.", "El viento rápido de los agujeros coronales se mueve a 500 a 800 kilómetros por segundo. Cerca del plano donde orbita la Tierra, el viento lento habitual va a unos 400 kilómetros por segundo."), ()),
         (x("Why speed matters", "Por qué importa la rapidez"), x("NOAA says fast wind brings geomagnetic storms and slow wind brings calm space weather. What happens also depends on the wind's density and the direction of its magnetic field.", "La NOAA dice que el viento rápido trae tormentas geomagnéticas y el lento trae un clima espacial tranquilo. Lo que pasa también depende de la densidad del viento y de la dirección de su campo magnético."), ()),
         (x("Sunspots and the cycle", "Las manchas solares y el ciclo"), x("Sunspots are cooler and darker than the surface around them, about 7,000 degrees Fahrenheit against about 10,000. Their count rises and falls in a cycle of approximately 11 years, from solar minimum, the lull, to solar maximum, the peak.", "Las manchas solares son más frías y oscuras que la superficie que las rodea, unos 7.000 grados Fahrenheit frente a unos 10.000. Su cantidad sube y baja en un ciclo de unos 11 años, del mínimo solar, la calma, al máximo solar, el punto más alto."), ()),
     ),
     "quiz": (
         (x("What is the usual speed of the slow solar wind near Earth's orbit?", "¿Cuál es la rapidez habitual del viento solar lento cerca de la órbita de la Tierra?"), (x("About 400 km/s", "Unos 400 km/s"), x("About 4 km/s", "Unos 4 km/s"), x("About 3,000 km/s", "Unos 3.000 km/s")), 0, x("NOAA gives about 400 kilometers per second for the common slow wind.", "La NOAA da unos 400 kilómetros por segundo para el viento lento común.")),
         (x("How long is the sunspot cycle, approximately?", "¿Cuánto dura aproximadamente el ciclo de manchas solares?"), (x("About 11 years", "Unos 11 años"), x("About 1 year", "Alrededor de 1 año"), x("About 100 years", "Unos 100 años")), 0, x("NOAA calls it an approximately 11 year repetition.", "La NOAA lo llama una repetición de unos 11 años.")),
         (x("What does NOAA say fast solar wind tends to bring?", "¿Qué dice la NOAA que suele traer el viento solar rápido?"), (x("Geomagnetic storms", "Tormentas geomagnéticas"), x("Calm space weather", "Clima espacial tranquilo"), x("Fewer sunspots", "Menos manchas solares")), 0, x("Fast wind brings geomagnetic storms; slow wind brings calm.", "El viento rápido trae tormentas geomagnéticas; el lento trae calma.")),
     ),
     "sources": (SP, SW), "also": ()},
    {"slug": "weather-flares", "title": x("Flares and coronal mass ejections", "Erupciones y eyecciones de masa coronal"),
     "intro": x("A flare is a burst of light and a CME is a cloud of plasma. They are linked but different.", "Una erupción es un destello de luz y una EMC es una nube de plasma. Están ligadas, pero son distintas."),
     "steps": (
         (x("What a flare is", "Qué es una erupción"), x("A solar flare is a large eruption of electromagnetic radiation from the Sun that lasts minutes to hours.", "Una erupción solar es una gran emisión de radiación electromagnética del Sol que dura de minutos a horas."), ()),
         (x("It arrives at light speed", "Llega a la velocidad de la luz"), x("Because a flare's burst travels at the speed of light, its effects on the sunlit side of Earth's upper atmosphere happen at the same time we see the flare.", "Como el destello de una erupción viaja a la velocidad de la luz, sus efectos en el lado iluminado de la atmósfera alta de la Tierra ocurren al mismo tiempo que vemos la erupción."), ()),
         (x("Rating flares", "Clasificar erupciones"), x("Flares are ranked by their peak soft X ray output, measured by NOAA's GOES satellites, in classes A, B, C, M and X. Each class is ten times the one before it.", "Las erupciones se clasifican por su máximo de rayos X blandos, medido por los satélites GOES de la NOAA, en las clases A, B, C, M y X. Cada clase es diez veces la anterior."), ()),
         (x("What a CME is", "Qué es una EMC"), x("A coronal mass ejection is a huge expulsion of plasma and magnetic field from the Sun's corona, which can carry billions of tons of material. CMEs range from slower than 250 km/s to nearly 3,000 km/s.", "Una eyección de masa coronal es una enorme expulsión de plasma y campo magnético de la corona del Sol, que puede llevar miles de millones de toneladas de material. Las EMC van desde menos de 250 km/s hasta casi 3.000 km/s."), ()),
         (x("Arrival time and the difference", "Tiempo de llegada y la diferencia"), x("The fastest Earth directed CMEs take 15 to 18 hours to arrive, and slower ones can take several days. A flare is a release of electromagnetic energy; a CME is plasma thrown away from the Sun. They often come together but are not the same thing.", "Las EMC más rápidas dirigidas a la Tierra tardan de 15 a 18 horas en llegar, y las más lentas pueden tardar varios días. Una erupción es una liberación de energía electromagnética; una EMC es plasma lanzado lejos del Sol. A menudo vienen juntas, pero no son lo mismo."), ()),
     ),
     "quiz": (
         (x("How long can the fastest Earth directed CMEs take to arrive?", "¿Cuánto pueden tardar en llegar las EMC más rápidas dirigidas a la Tierra?"), (x("15 to 18 hours", "De 15 a 18 horas"), x("About 8 minutes", "Unos 8 minutos"), x("About 3 weeks", "Unas 3 semanas")), 0, x("NOAA gives 15 to 18 hours for the fastest ones, and several days for slower ones.", "La NOAA da de 15 a 18 horas para las más rápidas y varios días para las más lentas.")),
         (x("Which flare class is the strongest?", "¿Qué clase de erupción es la más fuerte?"), (x("X", "X"), x("A", "A"), x("C", "C")), 0, x("The classes run A, B, C, M, X and each is ten times the previous.", "Las clases van de A, B, C, M a X y cada una es diez veces la anterior.")),
         (x("What is the main difference between a flare and a CME?", "¿Cuál es la diferencia principal entre una erupción y una EMC?"), (x("A flare is light, a CME is plasma", "Una llamarada es luz, una EMC es plasma"), x("A flare is plasma, a CME is light", "Una llamarada es plasma, una EMC es luz"), x("A CME is only a radio signal burst", "Una EMC es solo una ráfaga de señal de radio")), 0, x("NOAA describes the flare as electromagnetic energy release and the CME as ejected plasma and field.", "La NOAA describe la erupción como liberación de energía electromagnética y la EMC como plasma y campo expulsados.")),
     ),
     "sources": (CM, FL), "also": ()},
    {"slug": "weather-aurora", "title": x("The aurora", "La aurora"),
     "intro": x("The aurora happens when electrons crash into our upper atmosphere, and storms push it far from the poles.", "La aurora ocurre cuando electrones chocan con nuestra atmósfera alta, y las tormentas la empujan lejos de los polos."),
     "steps": (
         (x("What causes it", "Qué la causa"), x("NOAA describes aurora as electrons colliding with the upper reaches of Earth's atmosphere. The electrons are sped up in the magnetosphere, follow Earth's magnetic field to the polar regions and hit oxygen and nitrogen.", "La NOAA describe la aurora como electrones que chocan con las capas altas de la atmósfera de la Tierra. Los electrones se aceleran en la magnetosfera, siguen el campo magnético terrestre hasta las regiones polares y golpean el oxígeno y el nitrógeno."), ()),
         (x("How high it glows", "A qué altura brilla"), x("The aurora typically forms 80 to 500 kilometers above the surface.", "La aurora suele formarse de 80 a 500 kilómetros sobre la superficie."), ()),
         (x("Where to look", "Dónde mirar"), x("Two auroral ovals sit around the magnetic poles. The best viewing is roughly between 60 and 75 degrees north or south latitude. During large events it can reach as far south as the US, Europe and Asia.", "Dos óvalos de auroras rodean los polos magnéticos. La mejor vista está más o menos entre los 60 y 75 grados de latitud norte o sur. En eventos grandes puede llegar tan al sur como Estados Unidos, Europa y Asia."), ()),
         (x("When to look", "Cuándo mirar"), x("Late evening near midnight is when arcs often sway and a substorm often peaks, and early morning brings fainter cloud like forms. You need clear, dark skies, and the summer midnight sun at auroral latitudes blocks viewing.", "Al final de la tarde y cerca de la medianoche los arcos suelen ondular y una subtormenta suele alcanzar su máximo, y de madrugada aparecen formas más tenues como nubes. Necesitas cielos despejados y oscuros, y el sol de medianoche del verano en latitudes de auroras impide verlas."), ()),
         (x("Kp and the G scale", "Kp y la escala G"), x("The Kp index measures disturbance in Earth's magnetic field over three hour periods, as a whole number from 0 to 9. Kp of 5 or more indicates a storm. Kp 5 is G1, 6 is G2, 7 is G3, 8 is G4 and 9 is G5.", "El índice Kp mide la perturbación del campo magnético de la Tierra en períodos de tres horas, como un número entero de 0 a 9. Un Kp de 5 o más indica una tormenta. Kp 5 es G1, 6 es G2, 7 es G3, 8 es G4 y 9 es G5."), ()),
         (x("How far south each level reaches", "Hasta dónde llega cada nivel"), x("NOAA says G1 aurora is commonly seen at high latitudes such as northern Michigan and Maine, G3 reaches Illinois and Oregon, and G5 reaches Florida and southern Texas.", "La NOAA dice que la aurora G1 se ve comúnmente en latitudes altas como el norte de Michigan y Maine, la G3 llega a Illinois y Oregón, y la G5 llega a Florida y el sur de Texas."), ()),
     ),
     "quiz": (
         (x("What does NOAA say causes aurora?", "¿Qué dice la NOAA que causa la aurora?"), (x("Electrons hitting the upper air", "Electrones que chocan con el aire de las capas altas"), x("Moonlight reflecting off clouds", "La luz de la Luna reflejada en las nubes"), x("Sunlight bouncing off ice crystals", "La luz del Sol rebotando en cristales de hielo")), 0, x("Electrons hit oxygen and nitrogen high in the atmosphere.", "Los electrones golpean el oxígeno y el nitrógeno en lo alto de la atmósfera.")),
         (x("Which Kp value is a G1 storm?", "¿Qué valor de Kp es una tormenta G1?"), (x("Kp 5", "Kp 5"), x("Kp 1", "Kp 1"), x("Kp 9", "Kp 9")), 0, x("Kp 5 is G1, and Kp 5 or more indicates a storm.", "Kp 5 es G1, y un Kp de 5 o más indica una tormenta.")),
         (x("Roughly which latitudes give the best aurora viewing?", "¿Más o menos qué latitudes dan la mejor vista de la aurora?"), (x("60 to 75 degrees", "De 60 a 75 grados"), x("0 to 20 degrees", "De 0 a 20 grados"), x("30 to 40 degrees", "De 30 a 40 grados")), 0, x("NOAA says best viewing is about 60 to 75 degrees north or south.", "La NOAA dice que la mejor vista está a unos 60 a 75 grados norte o sur.")),
     ),
     "sources": (AU, SC, KP), "also": ()},
    {"slug": "weather-effects", "title": x("What space weather does to us", "Lo que el clima espacial nos hace"),
     "intro": x("Space weather can disturb satellites, power grids, radio and navigation, and NOAA rates it on three scales.", "El clima espacial puede perturbar satélites, redes eléctricas, radio y navegación, y la NOAA lo califica en tres escalas."),
     "steps": (
         (x("Three scales", "Tres escalas"), x("NOAA rates space weather from 1 to 5 on three scales: R for radio blackouts, S for solar radiation storms and G for geomagnetic storms. Level 1 is Minor, 2 Moderate, 3 Strong, 4 Severe and 5 Extreme.", "La NOAA califica el clima espacial de 1 a 5 en tres escalas: R para apagones de radio, S para tormentas de radiación solar y G para tormentas geomagnéticas. El nivel 1 es Menor, 2 Moderado, 3 Fuerte, 4 Severo y 5 Extremo."), ()),
         (x("R: radio blackouts", "R: apagones de radio"), x("X rays from a flare can degrade or block high frequency radio, the 3 to 30 MHz band, on the sunlit side. R1 starts at an M1 flare and R3 at X1. An R3 means a wide area blackout of that radio for about an hour.", "Los rayos X de una erupción pueden degradar o bloquear la radio de alta frecuencia, la banda de 3 a 30 MHz, en el lado iluminado. R1 empieza con una erupción M1 y R3 con X1. Un R3 significa un apagón de esa radio en una zona amplia durante cerca de una hora."), ()),
         (x("S: radiation storms", "S: tormentas de radiación"), x("Energetic particles can get into satellite electronics and cause failures. NOAA says S1 has no effect on astronauts, S3 means hazard avoidance is recommended on spacewalks, and S4 and S5 mean an unavoidable spacewalk hazard.", "Las partículas energéticas pueden meterse en la electrónica de los satélites y causar fallas. La NOAA dice que S1 no afecta a los astronautas, en S3 se recomienda evitar riesgos en las caminatas espaciales, y S4 y S5 implican un riesgo inevitable en una caminata espacial."), ()),
         (x("G: power and satellites", "G: energía y satélites"), x("Geomagnetic storms can drive harmful currents through power grids and pipelines. They can also heat the upper atmosphere, adding drag to satellites in low Earth orbit. NOAA lists possible grid collapse at G5.", "Las tormentas geomagnéticas pueden hacer circular corrientes dañinas por las redes eléctricas y los oleoductos. También pueden calentar la atmósfera alta, lo que aumenta el arrastre sobre los satélites en órbita terrestre baja. La NOAA menciona un posible colapso de la red en G5."), ()),
         (x("GPS and navigation", "GPS y navegación"), x("Storms change how signals pass through the ionosphere and can create GPS position errors. NOAA says satellite navigation can be degraded for days at G5.", "Las tormentas cambian cómo pasan las señales por la ionosfera y pueden crear errores de posición del GPS. La NOAA dice que la navegación por satélite puede degradarse durante días en G5."), ()),
     ),
     "quiz": (
         (x("Which NOAA scale covers radio blackouts caused by flares?", "¿Qué escala de la NOAA cubre los apagones de radio causados por erupciones?"), (x("R", "R"), x("S", "S"), x("G", "G")), 0, x("R is for radio blackouts, S for radiation storms and G for geomagnetic storms.", "R es para apagones de radio, S para tormentas de radiación y G para tormentas geomagnéticas.")),
         (x("What can extra upper atmosphere heating during a geomagnetic storm do to low orbit satellites?", "¿Qué puede hacer a los satélites de órbita baja el calentamiento extra de la atmósfera alta en una tormenta geomagnética?"), (x("Add drag", "Aumentar el arrastre"), x("Make them lighter", "Hacerlos más ligeros"), x("Stop them spinning", "Dejar de girar")), 0, x("NOAA says the heating raises density and causes extra drag.", "La NOAA dice que el calentamiento aumenta la densidad y causa más arrastre.")),
         (x("What does the top level, 5, of each scale mean?", "¿Qué significa el nivel más alto, 5, de cada escala?"), (x("Extreme", "Extremo"), x("Minor", "Menor"), x("Moderate", "Moderado")), 0, x("The levels run Minor, Moderate, Strong, Severe, Extreme.", "Los niveles son Menor, Moderado, Fuerte, Severo y Extremo.")),
     ),
     "sources": (FL, SC, GM, IM), "also": ()},
)

ES["The Sun's wind and flares, the aurora, and what space weather can do, in NOAA's own words."] = "El viento y las erupciones del Sol, la aurora y lo que puede hacer el clima espacial, con las palabras de la NOAA."
UI_ES = {"Space weather and the aurora": "Clima espacial y auroras"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Space weather lessons (academy_weather.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-weather.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
