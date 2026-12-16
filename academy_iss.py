"""Astro Academy, topic 12: Life on the International Space Station (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge
kept only in this browser. Every fact is NASA's or the Canadian Space Agency's, from the page named under Sources and read on the day in docs/research_iss.json (gaps in docs/ACADEMY.md): no ESA or JAXA page was read. Our own words; no hyphens in copy. x(english, spanish) keeps each string beside
its Spanish; the Spanish file is made from ES (`python3 academy_iss.py --es`)."""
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
NA = "https://www.nasa.gov/"
HOME = src("NASA: the International Space Station", "NASA: la Estación Espacial Internacional", NA + "international-space-station/")
FACTS = src("NASA: space station facts and figures", "NASA: datos y cifras de la estación espacial", NA + "international-space-station/space-station-facts-and-figures/")
REF = src("NASA: International Space Station reference", "NASA: referencia de la Estación Espacial Internacional", NA + "reference/international-space-station/")
KIDS = src("NASA: what is the International Space Station", "NASA: qué es la Estación Espacial Internacional", NA + "learning-resources/for-kids-and-students/what-is-the-international-space-station-grades-5-8/")
ECLSS = src("NASA: environmental control and life support systems", "NASA: sistemas de control ambiental y soporte vital", NA + "reference/environmental-control-and-life-support-systems-eclss/")
SUITS = src("NASA: spacesuits", "NASA: trajes espaciales", NA + "humans-in-space/astronauts/spacesuits/")
EXER = src("NASA: astronaut exercise", "NASA: el ejercicio de los astronautas", NA + "missions/station/iss-research/astronaut-exercise/")
BODY = src("NASA: the human body in space", "NASA: el cuerpo humano en el espacio", NA + "humans-in-space/the-human-body-in-space/")
SLEEP = src("Canadian Space Agency: sleeping in space", "Agencia Espacial Canadiense: dormir en el espacio", "https://www.asc-csa.gc.ca/eng/astronauts/living-in-space/sleeping-in-space.asp")
DAY = src("NASA podcast: a day in space", "Pódcast de la NASA: un día en el espacio", NA + "podcasts/curious-universe/a-day-in-space/")
FOOD = src("NASA: space food fact sheet", "NASA: ficha sobre la comida espacial", NA + "wp-content/uploads/2015/05/167750main_fs_spacefood508c.pdf")
SLB = src("NASA: sleep accommodations technical brief", "NASA: informe técnico sobre el sueño", NA + "wp-content/uploads/2023/12/ochmo-tb-041-sleep-accommodations.pdf")
BONE = src("NASA: bone loss technical brief", "NASA: informe técnico sobre la pérdida ósea", NA + "wp-content/uploads/2023/12/ochmo-tb-030-bone-loss.pdf")

DIAGRAMS = {
    "iss-meet": ('<circle cx="190" cy="200" r="60" ' + S + '/><g data-from="1"><rect x="170" y="150" width="40" height="30" rx="4" ' + S + '/></g><g data-from="2"><path d="M80 165 H300" ' + S + '/><rect x="80" y="150" width="40" height="30" ' + S + '/><rect x="260" y="150" width="40" height="30" ' + S + '/></g>'
                 '<g data-from="3"><ellipse cx="190" cy="200" rx="130" ry="90" ' + S + '/></g>'),
    "iss-day": ('<g data-from="1"><rect x="90" y="140" width="80" height="140" rx="8" ' + S + '/></g><g data-from="3"><circle cx="270" cy="170" r="22" ' + S + '/><path d="M270 148 V132" ' + S + '/></g><g data-from="4"><rect x="230" y="220" width="70" height="40" rx="6" ' + S + '/></g><g data-from="5"><path d="M210 290 H300 M225 275 V290 M285 275 V290" ' + S + '/></g>'),
    "iss-water": ('<g data-from="1"><path d="M190 120 C150 180 150 220 190 220 C230 220 230 180 190 120Z" ' + S + '/></g><g data-from="3"><path d="M110 260 H190 M190 260 V290 M110 260 V290" ' + S + '/></g><g data-from="4"><path d="M250 250 H300" ' + S + '/></g><g data-from="5"><circle cx="270" cy="170" r="24" ' + S + '/></g>'),
    "iss-walks": ('<g data-from="1"><circle cx="190" cy="140" r="24" ' + S + '/><path d="M150 230 C150 180 230 180 230 230 V290 H150Z" ' + S + '/></g><g data-from="3"><path d="M110 200 H150 M230 200 H270" ' + S + '/></g><g data-from="4"><path d="M80 300 H300" ' + S + '/></g>'),
}
LABELS = ()

def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}

LESSONS = (
    _l("iss-meet", x("Meet the International Space Station", "Conoce la Estación Espacial Internacional"),
       x("The size, orbit, crew and builders of the biggest object humans have put in orbit.", "El tamaño, la órbita, la tripulación y los constructores del mayor objeto que los humanos han puesto en órbita."),
       ((x("A house in the sky", "Una casa en el cielo"), x("NASA says the station's pressurized rooms are about as big as a six bedroom house, and its facts page gives its mass as 925,335 pounds (419,725 kilograms).", "La NASA dice que las habitaciones presurizadas de la estación son tan grandes como una casa de seis dormitorios, y su página de datos da su masa como 925.335 libras (419.725 kilogramos)."), ()),
        (x("A very wide frame", "Una estructura muy ancha"), x("The long beam that carries the solar arrays, the truss, is 310 feet (94 meters) long. Eight solar arrays provide 75 to 90 kilowatts of power.", "La larga viga que sostiene los paneles solares, la armadura, mide 310 pies (94 metros). Ocho paneles solares dan de 75 a 90 kilovatios de potencia."), ()),
        (x("Fast and high", "Rápida y alta"), x("It flies between about 370 and 460 kilometers up, tilted 51.6 degrees to the equator, so it passes over more than 90 percent of the inhabited Earth. It moves at about five miles per second, circles Earth 16 times in 24 hours and sees 16 sunrises and sunsets.", "Vuela entre unos 370 y 460 kilómetros de altura, inclinada 51,6 grados respecto al ecuador, así que pasa sobre más del 90 por ciento de la Tierra habitada. Se mueve a unas cinco millas por segundo, da 16 vueltas a la Tierra en 24 horas y ve 16 amaneceres y atardeceres."), ()),
        (x("Five agencies, one station", "Cinco agencias, una estación"), x("The space agencies of the United States, Russia, Europe, Japan and Canada run it. NASA says the partnership spans 15 countries. Construction began in 1998 and was completed in 2011.", "Las agencias espaciales de Estados Unidos, Rusia, Europa, Japón y Canadá la operan. La NASA dice que la alianza abarca 15 países. La construcción empezó en 1998 y terminó en 2011."), ()),
        (x("Home since 2000", "Hogar desde 2000"), x("The first crew docked on November 2, 2000, and people have lived aboard continuously since. A crew of seven lives and works there, and NASA marked 25 years of continuous presence on November 2, 2025.", "La primera tripulación llegó el 2 de noviembre de 2000, y desde entonces hay personas viviendo a bordo sin interrupción. Una tripulación de siete vive y trabaja allí, y la NASA celebró 25 años de presencia continua el 2 de noviembre de 2025."), ())),
       ((x("How many times does the station orbit Earth in 24 hours?", "¿Cuántas veces orbita la estación la Tierra en 24 horas?"), (x("16", "16"), x("4", "4"), x("90", "90")), 0, x("NASA says it makes 16 orbits and sees 16 sunrises and sunsets each day.", "La NASA dice que da 16 órbitas y ve 16 amaneceres y atardeceres cada día.")),
        (x("When did the first crew arrive to live aboard?", "¿Cuándo llegó la primera tripulación a vivir a bordo?"), (x("November 2, 2000", "El 2 de noviembre de 2000"), x("1984", "1984"), x("2011", "2011")), 0, x("The first crew docked on November 2, 2000; 2011 is when construction finished.", "La primera tripulación llegó el 2 de noviembre de 2000; en 2011 terminó la construcción.")),
        (x("How many space agencies run the station?", "¿Cuántas agencias espaciales operan la estación?"), (x("Five", "Cinco"), x("Two", "Dos"), x("Fifteen", "Quince")), 0, x("The United States, Russia, Europe, Japan and Canada; fifteen is the number of countries involved.", "Estados Unidos, Rusia, Europa, Japón y Canadá; quince es el número de países involucrados.")),),
       (FACTS, REF, KIDS, HOME)),
    _l("iss-day", x("A day on board", "Un día a bordo"),
       x("How astronauts sleep, eat and exercise in a place where nothing stays put.", "Cómo duermen, comen y hacen ejercicio los astronautas en un lugar donde nada se queda quieto."),
       ((x("Sleeping in a bag on the wall", "Dormir en una bolsa en la pared"), x("Crew members sleep in sleeping bags fixed to a wall, floor or ceiling so they do not drift. They have personal sleep compartments about the size of a telephone booth, with a lamp, a pillow and an air vent.", "Los tripulantes duermen en bolsas de dormir sujetas a una pared, el piso o el techo para no flotar. Tienen compartimentos personales para dormir, del tamaño de una cabina telefónica, con una lámpara, una almohada y una salida de aire."), ()),
        (x("Why the vent matters", "Por qué importa la salida de aire"), x("In weightlessness exhaled carbon dioxide does not drift away and could form a bubble around the sleeper's head, so astronauts sleep near an air vent.", "Sin gravedad, el dióxido de carbono que se exhala no se aleja y podría formar una burbuja alrededor de la cabeza de quien duerme, así que los astronautas duermen cerca de una salida de aire."), ()),
        (x("Hours and sunrises", "Horas y amaneceres"), x("The Canadian Space Agency says astronauts are scheduled about 8.5 hours of sleep a day, though many feel rested after about 6. With 16 sunrises and sunsets every 24 hours, they keep to Greenwich Mean Time to stay on schedule.", "La Agencia Espacial Canadiense dice que a los astronautas se les programan unas 8,5 horas de sueño al día, aunque muchos se sienten descansados con unas 6. Con 16 amaneceres y atardeceres cada 24 horas, siguen la hora media de Greenwich para mantener el horario."), ()),
        (x("Meals", "Comidas"), x("NASA says crew food is precooked or processed so it needs no refrigeration, except fresh fruit and vegetables, which spoil within days. It comes dried (add water), heat treated, irradiated or in natural form, and crew members choose their menus. NASA says food is not sent in tubes. That fact sheet covers the shuttle and station era.", "La NASA dice que la comida de la tripulación viene precocida o procesada para no necesitar refrigeración, salvo las frutas y verduras frescas, que se echan a perder en días. Viene deshidratada (se le añade agua), tratada con calor, irradiada o en forma natural, y los tripulantes eligen sus menús. La NASA dice que la comida no se envía en tubos. Esa ficha cubre la era del transbordador y de la estación."), ()),
        (x("Two hours of exercise", "Dos horas de ejercicio"), x("NASA says crews now average about two hours of exercise a day, using a weight lifting machine, a treadmill and a cycle. Without gravity, bone and muscle become smaller and weaker, so exercise is how crews fight that loss.", "La NASA dice que las tripulaciones hacen ahora unas dos horas de ejercicio al día, con una máquina de pesas, una caminadora y una bicicleta. Sin gravedad, hueso y músculo se hacen más pequeños y débiles, y el ejercicio es cómo la tripulación combate esa pérdida."), ())),
       ((x("Why do astronauts sleep near an air vent?", "¿Por qué duermen los astronautas cerca de una salida de aire?"), (x("Exhaled carbon dioxide could pool", "El dióxido de carbono exhalado podría acumularse"), x("It is always warmer near the vent", "Siempre hace más calor cerca de la rejilla"), x("It is quieter beside the air vent", "Hay más silencio junto a la rejilla de aire")), 0, x("In weightlessness exhaled carbon dioxide does not drift away.", "Sin gravedad, el dióxido de carbono exhalado no se aleja.")),
        (x("About how much exercise do crews average per day now?", "¿Cuánto ejercicio hacen ahora las tripulaciones al día, en promedio?"), (x("Two hours", "Dos horas"), x("Ten minutes", "Diez minutos"), x("Ten hours", "Diez horas")), 0, x("NASA says crews average about two hours a day.", "La NASA dice que hacen unas dos horas al día.")),
        (x("How do astronauts keep a steady schedule despite 16 sunrises a day?", "¿Cómo mantienen un horario estable los astronautas pese a 16 amaneceres al día?"), (x("They use Greenwich Mean Time", "Usan la hora media de Greenwich"), x("They follow the pad's local time", "Siguen la hora local de la plataforma"), x("They sleep when it is dark outside", "Duermen cuando oscurece afuera")), 0, x("The Canadian Space Agency says they use Greenwich Mean Time.", "La Agencia Espacial Canadiense dice que usan la hora media de Greenwich.")),),
       (SLEEP, SLB, DAY, FOOD, EXER)),
    _l("iss-water", x("Water, air and waste", "Agua, aire y desechos"),
       x("The station recycles most of its water and makes its own oxygen.", "La estación recicla la mayor parte de su agua y fabrica su propio oxígeno."),
       ((x("Almost nothing is wasted", "Casi nada se desperdicia"), x("NASA's life support system has three key parts. Its water system reclaims wastewater including crew members' urine, moisture in the cabin air, and water from spacesuit cooling systems.", "El sistema de soporte vital de la NASA tiene tres partes clave. Su sistema de agua recupera aguas residuales, incluida la orina de la tripulación, la humedad del aire de la cabina y el agua de los sistemas de enfriamiento de los trajes espaciales."), ()),
        (x("About 90 percent back", "Cerca del 90 por ciento de vuelta"), x("NASA says the water system can recover and recycle about 90 percent of the water on the station.", "La NASA dice que el sistema de agua puede recuperar y reciclar cerca del 90 por ciento del agua de la estación."), ()),
        (x("Oxygen from water", "Oxígeno del agua"), x("A machine splits recycled water into oxygen and hydrogen with electricity, a process called electrolysis. The oxygen goes to the cabin air.", "Una máquina separa el agua reciclada en oxígeno e hidrógeno con electricidad, un proceso llamado electrólisis. El oxígeno va al aire de la cabina."), ()),
        (x("What happens to the hydrogen", "Qué pasa con el hidrógeno"), x("The leftover hydrogen is either vented into space or sent to a system that handles carbon dioxide.", "El hidrógeno sobrante se expulsa al espacio o se envía a un sistema que trata el dióxido de carbono."), ()),
        (x("Cleaning the air", "Limpiar el aire"), x("Carbon dioxide is removed with molecular sieves, which separate gases by size. Air also flows through three separate units that remove trace contaminants.", "El dióxido de carbono se retira con tamices moleculares, que separan los gases por tamaño. El aire también pasa por tres unidades separadas que eliminan contaminantes en trazas."), ())),
       ((x("About how much of the station's water is recovered?", "¿Qué parte del agua de la estación se recupera, aproximadamente?"), (x("About 90 percent", "Cerca del 90 por ciento"), x("About 10 percent", "Cerca del 10 por ciento"), x("None", "Nada")), 0, x("NASA says about 90 percent is recovered and recycled.", "La NASA dice que cerca del 90 por ciento se recupera y recicla.")),
        (x("How is oxygen made on board?", "¿Cómo se fabrica el oxígeno a bordo?"), (x("By splitting water with electricity", "Separando agua con electricidad"), x("By burning rocket fuel in a chamber", "Quemando combustible de cohete en una cámara"), x("By melting ice collected from comets", "Derritiendo hielo recogido de cometas")), 0, x("The oxygen generator electrolyzes water from the recovery system.", "El generador de oxígeno electroliza el agua del sistema de recuperación.")),
        (x("Which of these is a source of recycled water?", "¿Cuál de estas es una fuente de agua reciclada?"), (x("Urine and cabin humidity", "Orina y humedad de la cabina"), x("Rainwater collected outside", "Agua de lluvia recogida afuera"), x("Seawater pumped up from Earth", "Agua de mar bombeada desde la Tierra")), 0, x("The system reclaims wastewater including urine and cabin humidity.", "El sistema recupera aguas residuales, incluidas la orina y la humedad de la cabina.")),),
       (ECLSS,)),
    _l("iss-walks", x("Spacewalks and the body in microgravity", "Caminatas espaciales y el cuerpo en microgravedad"),
       x("Working outside takes a special suit, and living in weightlessness changes the body.", "Trabajar afuera requiere un traje especial, y vivir sin peso cambia el cuerpo."),
       ((x("Why go outside", "Por qué salir"), x("Spacewalks are mostly for maintenance and upgrades, such as installing hardware or new cameras. NASA says more than 260 spacewalks have been done for assembly, maintenance and reconfiguration. The first station spacewalk was December 7, 1998.", "Las caminatas espaciales son sobre todo de mantenimiento y mejoras, como instalar equipos o cámaras nuevas. La NASA dice que se han hecho más de 260 para ensamblaje, mantenimiento y reconfiguración. La primera caminata de la estación fue el 7 de diciembre de 1998."), ()),
        (x("Long days outside", "Días largos afuera"), x("NASA's example of a June 2018 spacewalk lasted 6 hours 49 minutes. The longest spacewalk ever, 8 hours 56 minutes, was on March 10, 2001.", "El ejemplo de la NASA de una caminata de junio de 2018 duró 6 horas 49 minutos. La caminata más larga de la historia, de 8 horas 56 minutos, fue el 10 de marzo de 2001."), ()),
        (x("A suit that is a small spacecraft", "Un traje que es una nave pequeña"), x("Spacewalkers wear a backpack with electricity, a fan, carbon dioxide removal, a water tank for cooling and a two way radio. A tight garment has about 300 feet of tubes with chilled water. They stay tethered to the station.", "Quienes caminan en el espacio llevan una mochila con electricidad, un ventilador, retiro de dióxido de carbono, un tanque de agua para enfriar y una radio de dos vías. Una prenda ajustada tiene unos 300 pies de tubos con agua fría. Permanecen sujetos a la estación con cables."), ()),
        (x("Fluids shift and bones thin", "Los fluidos se desplazan y los huesos se adelgazan"), x("In microgravity body fluids move toward the head, which may press on the eyes and cause vision problems. NASA says weight bearing bones lose on average 1 to 1.5 percent of their mineral density per month.", "En microgravedad los fluidos del cuerpo se mueven hacia la cabeza, lo que puede presionar los ojos y causar problemas de visión. La NASA dice que los huesos que soportan peso pierden en promedio de 1 a 1,5 por ciento de su densidad mineral al mes."), ()),
        (x("Fighting back", "Contraatacar"), x("Without gravity muscles also weaken, which is why exercise and diet matter. NASA says the bone loss risk grows on missions longer than about 90 to 100 days.", "Sin gravedad los músculos también se debilitan, por eso importan el ejercicio y la dieta. La NASA dice que el riesgo de pérdida ósea crece en misiones de más de unos 90 a 100 días."), ())),
       ((x("What is the main purpose of station spacewalks?", "¿Cuál es el propósito principal de las caminatas espaciales de la estación?"), (x("Maintenance and upgrades", "Mantenimiento y mejoras"), x("Sightseeing trips outside", "Paseos turísticos afuera"), x("Collecting rocks from the Moon", "Recoger rocas de la Luna")), 0, x("NASA describes them as for maintenance and upgrades, such as installing hardware.", "La NASA las describe como de mantenimiento y mejoras, como instalar equipos.")),
        (x("How much mineral density do weight bearing bones lose per month in space, on average?", "¿Cuánta densidad mineral pierden al mes en el espacio, en promedio, los huesos que soportan peso?"), (x("1 to 1.5 percent", "De 1 a 1,5 por ciento"), x("10 to 15 percent", "De 10 a 15 por ciento"), x("Almost none at all", "Casi nada en absoluto")), 0, x("NASA's human body page gives 1 to 1.5 percent per month.", "La página del cuerpo humano de la NASA da de 1 a 1,5 por ciento al mes.")),
        (x("Where do body fluids move in microgravity?", "¿Hacia dónde se mueven los fluidos del cuerpo en microgravedad?"), (x("Toward the head", "Hacia la cabeza"), x("Toward the feet", "Hacia los pies"), x("They stay the same", "Se quedan igual")), 0, x("NASA says fluids shift upward to the head, which can affect the eyes.", "La NASA dice que los fluidos suben hacia la cabeza, lo que puede afectar los ojos.")),),
       (SUITS, REF, BODY, EXER, BONE)),
)

ES["Size, orbit, sleep, food, water and spacewalks aboard the station, in NASA's and the Canadian Space Agency's own words."] = "Tamaño, órbita, sueño, comida, agua y caminatas espaciales a bordo de la estación, con las palabras de la NASA y la Agencia Espacial Canadiense."
UI_ES = {"Life on the International Space Station": "La vida en la Estación Espacial Internacional"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Space station lessons (academy_iss.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-iss.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
