"""Astro Academy, topic: Moon phases and eclipses (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 or 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA Science page named under Sources and read on 2026-12-14 in docs/research_eclipses.json. Our own words; no hyphens in copy.
Left out because the research does not cover them (its gaps): why lunar eclipses are not monthly, how the three kinds of lunar eclipse differ in detail, how long a lunar
eclipse lasts beyond "over an hour" for one 2015 example, what to expect during an eclipse (temperature drop, animals), how to build a pinhole projector, the future
eclipse dates (the page gives them, but the lesson would age), and any safety advice that is not on NASA's eclipse safety page. The lunar eclipse is called safe to watch
with the naked eye only on NASA's eclipse overview page, so the safety lesson stays on the safety page alone.
GLOSSARY: (term, lesson slug, step index counted from 0, Spanish name); each term is defined in its own words by that step.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_eclipses.py --es`)."""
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
PH = src("NASA Science: Moon Phases", "NASA Science: Fases de la Luna", "https://science.nasa.gov/moon/moon-phases/")
MF = src("NASA Science: Moon Facts", "NASA Science: Datos de la Luna", "https://science.nasa.gov/moon/facts/")
EC = src("NASA Science: Eclipses overview", "NASA Science: Resumen de los eclipses", "https://science.nasa.gov/eclipses/")
TY = src("NASA Science: Eclipse types", "NASA Science: Tipos de eclipses", "https://science.nasa.gov/eclipses/types/")
SF = src("NASA Science: Eclipse safety", "NASA Science: Seguridad en los eclipses", "https://science.nasa.gov/eclipses/safety/")
GE = src("NASA Science: Eclipse geometry", "NASA Science: Geometría de los eclipses", "https://science.nasa.gov/eclipses/geometry/")
FQ = src("NASA Science: Eclipse FAQ", "NASA Science: Preguntas frecuentes sobre eclipses", "https://science.nasa.gov/eclipses/faq/")
GL = src("NASA Science: Eclipse glossary", "NASA Science: Glosario de eclipses", "https://science.nasa.gov/eclipses/glossary/")
TL = src("NASA Science: Total lunar eclipse of 27 September 2015", "NASA Science: Eclipse lunar total del 27 de septiembre de 2015", "https://science.nasa.gov/eclipses/types/total-lunar-eclipse/")

DIAGRAMS = {
    "phases-why": ('<circle cx="50" cy="60" r="26" ' + S + '/><circle cx="160" cy="200" r="22" ' + S + '/><g data-from="1"><circle cx="160" cy="200" r="90" class="arc dash" ' + S + '/></g>'
                   '<g data-from="2"><circle cx="250" cy="200" r="12" ' + S + '/><path d="M250 188 A12 12 0 0 0 250 212 Z" class="dot"/></g><g data-from="3"><circle cx="160" cy="110" r="6" class="dot"/><circle cx="70" cy="200" r="6" class="dot"/><circle cx="160" cy="290" r="6" class="dot"/></g>'
                   '<g data-from="4"><path d="M120 320 H260 M244 306 l16 14 l-16 14" ' + S + '/></g><g data-from="5"><circle cx="270" cy="60" r="14" class="dot"/><circle cx="230" cy="60" r="14" ' + S + '/></g><g data-from="6"><path d="M110 120 C150 90 200 90 240 120" class="arc dash" ' + S + '/></g>'),
    "phases-face": ('<circle cx="80" cy="190" r="34" ' + S + '/><g data-from="1"><circle cx="240" cy="190" r="22" ' + S + '/><path d="M218 190 H258" class="arc" ' + S + '/></g><g data-from="2"><path d="M110 170 H218 M110 210 H218" class="arc dash" ' + S + '/></g>'
                   '<g data-from="3"><circle cx="160" cy="90" r="22" ' + S + '/><path d="M160 68 A22 22 0 0 1 160 112 Z" class="dot"/></g><g data-from="4"><circle cx="160" cy="290" r="22" class="dot"/></g><g data-from="5"><path d="M60 330 H260 M76 316 l-16 14 l16 14 M244 316 l16 14 l-16 14" ' + S + '/></g>'),
    "eclipse-how": ('<circle cx="50" cy="190" r="34" ' + S + '/><g data-from="1"><circle cx="160" cy="190" r="12" ' + S + '/><circle cx="270" cy="190" r="22" ' + S + '/></g><g data-from="2"><path d="M172 184 L270 150 M172 196 L270 230" class="arc dash" ' + S + '/></g>'
                    '<g data-from="3"><path d="M90 190 H148" class="arc" ' + S + '/><path d="M230 170 L270 190 L230 210 Z" class="dot"/></g><g data-from="4"><circle cx="210" cy="120" r="9" class="dot"/><circle cx="210" cy="260" r="9" class="dot"/><path d="M60 300 H270" class="arc dash" ' + S + '/></g>'
                    '<g data-from="5"><circle cx="160" cy="60" r="20" ' + S + '/><circle cx="160" cy="60" r="12" class="dot"/></g><g data-from="6"><path d="M80 330 H240" class="arc" ' + S + '/><circle cx="150" cy="330" r="6" class="dot"/></g>'),
    "eclipse-safe": ('<circle cx="160" cy="70" r="30" ' + S + '/><g data-from="1"><rect x="90" y="190" width="140" height="44" rx="10" ' + S + '/><path d="M160 190 V234" class="arc" ' + S + '/></g><g data-from="2"><circle cx="124" cy="212" r="10" class="dot"/><circle cx="196" cy="212" r="10" class="dot"/></g>'
                    '<g data-from="3"><path d="M100 270 L220 330" class="arc" ' + S + '/><path d="M220 270 L100 330" class="arc" ' + S + '/></g><g data-from="4"><path d="M60 280 H80 M240 280 H260" class="arc" ' + S + '/></g><g data-from="5"><circle cx="160" cy="130" r="10" class="dot"/><path d="M160 100 V120" class="arc" ' + S + '/></g><g data-from="6"><rect x="236" y="180" width="50" height="50" rx="6" class="arc dash" ' + S + '/><circle cx="262" cy="206" r="6" class="dot"/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("phases-why", x("Why the Moon changes shape", "Por qué la Luna cambia de forma"),
       x("The Moon only seems to change, and the Sun's light is the reason.", "La Luna solo parece cambiar, y la luz del Sol es la razón."),
       ((x("No light of its own", "Sin luz propia"), x("The Moon makes no light of its own. The Sun always lights half of it.", "La Luna no hace luz propia. El Sol siempre ilumina la mitad."), ()),
        (x("What a phase is", "Qué es una fase"), x("A phase is how much of the lit half we can see from Earth. It changes as the Moon travels around its orbit.", "Una fase es cuánto de esa mitad iluminada podemos ver desde la Tierra. Cambia mientras la Luna recorre su órbita."), ()),
        (x("Eight named phases", "Ocho fases con nombre"), x("In order they are New Moon, Waxing crescent, First quarter, Waxing gibbous, Full Moon, Waning gibbous, Third quarter and Waning crescent. Third quarter is also called last quarter.", "En orden son Luna nueva, Luna creciente, Cuarto creciente, Gibosa creciente, Luna llena, Gibosa menguante, Cuarto menguante y Luna menguante. El cuarto menguante también se llama último cuarto."), ()),
        (x("A cycle every month", "Un ciclo cada mes"), x("The phases repeat about once a month, every 29.5 days.", "Las fases se repiten más o menos una vez al mes, cada 29.5 días."), ()),
        (x("Full and new", "Llena y nueva"), x("At full moon the side facing us is fully lit by the Sun. At new moon the far side has full sunlight and the side facing us is in night.", "En luna llena el lado que mira hacia nosotros está totalmente iluminado por el Sol. En luna nueva el lado oculto tiene toda la luz del Sol y el lado que nos mira está de noche."), ()),
        (x("Two different months", "Dos meses distintos"), x("The Moon's orbit takes 27.322 days, but the cycle of phases takes 29.5 days. The cycle seems longer because Earth is also moving around the Sun.", "La órbita de la Luna dura 27.322 días, pero el ciclo de fases dura 29.5 días. El ciclo parece más largo porque la Tierra también se mueve alrededor del Sol."), ())),
       ((x("Where does the light we see on the Moon come from?", "¿De dónde viene la luz que vemos en la Luna?"), (x("The Moon makes its own light", "La Luna hace su propia luz"), x("The Sun lights it", "El Sol la ilumina"), x("Earth glows onto it", "La Tierra brilla sobre ella")), 1, x("The Moon makes no light of its own, and the Sun always lights half of it.", "La Luna no hace luz propia, y el Sol siempre ilumina la mitad.")),
        (x("How often do the phases repeat?", "¿Cada cuánto se repiten las fases?"), (x("About every 29.5 days", "Más o menos cada 29.5 días"), x("About every 7 days", "Más o menos cada 7 días"), x("About once a year", "Más o menos una vez al año")), 0, x("The phases repeat about once a month, every 29.5 days.", "Las fases se repiten más o menos una vez al mes, cada 29.5 días.")),
        (x("How long does the Moon's orbit take?", "¿Cuánto dura la órbita de la Luna?"), (x("29.5 days", "29.5 días"), x("27.322 days", "27.322 días"), x("365 days", "365 días")), 1, x("The orbit takes 27.322 days. The phases take longer because Earth moves around the Sun too.", "La órbita dura 27.322 días. Las fases tardan más porque la Tierra también se mueve alrededor del Sol."))),
       (PH, MF)),
    _l("phases-face", x("Why we only see one side", "Por qué solo vemos un lado"),
       x("The Moon turns, but we always look at the same face.", "La Luna gira, pero siempre vemos la misma cara."),
       ((x("One face", "Una sola cara"), x("The Moon spins once for each trip it makes around Earth. So people on Earth only ever see one side.", "La Luna gira una vez por cada vuelta que da alrededor de la Tierra. Por eso las personas en la Tierra solo ven un lado."), ()),
        (x("Tidally locked", "Acoplada por marea"), x("NASA says the Moon is tidally locked to Earth. It spins at the same rate it orbits, so the same half always faces us.", "La NASA dice que la Luna está acoplada por marea a la Tierra. Gira al mismo ritmo que orbita, así que la misma mitad siempre nos mira."), ()),
        (x("Not a dark side", "No es un lado oscuro"), x("The far side gets sunlight too. At new moon it has full sunlight, and NASA calls the name dark side misleading.", "El lado oculto también recibe luz del Sol. En luna nueva tiene toda la luz, y la NASA dice que el nombre lado oscuro engaña."), ()),
        (x("The face stays, the light changes", "La cara se queda, la luz cambia"), x("At full moon the side facing us is fully lit. The side we see stays the same, but how much of it is lit changes.", "En luna llena el lado que nos mira está totalmente iluminado. El lado que vemos es el mismo, pero cambia cuánto de él está iluminado."), ()),
        (x("How far away", "A qué distancia"), x("The Moon is on average 238,855 miles (384,400 kilometers) from Earth. Its orbit takes 27.322 days.", "La Luna está en promedio a 238,855 millas (384,400 kilómetros) de la Tierra. Su órbita dura 27.322 días."), ())),
       ((x("How often does the Moon spin?", "¿Cada cuánto gira la Luna sobre sí misma?"), (x("Once for each trip around Earth", "Una vez por cada vuelta alrededor de la Tierra"), x("Once a day", "Una vez al día"), x("It does not spin", "No gira")), 0, x("It spins once for each trip around Earth.", "Gira una vez por cada vuelta alrededor de la Tierra.")),
        (x("What does tidally locked mean for us on Earth?", "¿Qué significa para nosotros en la Tierra que esté acoplada por marea?"), (x("We see the whole Moon", "Vemos toda la Luna"), x("We only ever see one side", "Solo vemos siempre un lado"), x("The Moon is always full", "La Luna siempre está llena")), 1, x("The same half always faces us.", "La misma mitad siempre nos mira.")),
        (x("What does NASA say about the name dark side?", "¿Qué dice la NASA sobre el nombre lado oscuro?"), (x("It is the official name", "Es el nombre oficial"), x("It is exactly right", "Es totalmente correcto"), x("It is misleading", "Engaña")), 2, x("The far side gets sunlight, so NASA calls the name misleading.", "El lado oculto recibe luz del Sol, así que la NASA dice que el nombre engaña."))),
       (PH, MF)),
    _l("eclipse-how", x("How eclipses happen", "Cómo ocurren los eclipses"),
       x("An eclipse is a shadow, and the shadow has parts and a timing.", "Un eclipse es una sombra, y la sombra tiene partes y un momento."),
       ((x("Two families", "Dos familias"), x("Solar eclipses come in four types: total, partial, hybrid and annular. Lunar eclipses come in three: total, partial and penumbral.", "Los eclipses solares son de cuatro tipos: total, parcial, híbrido y anular. Los eclipses lunares son de tres: total, parcial y penumbral."), ()),
        (x("A lunar eclipse", "Un eclipse lunar"), x("A lunar eclipse happens at full moon, when Earth is directly between the Sun and the Moon. Earth's shadow dims the Moon, and it can turn a striking red over a few hours. NASA says watching one with the naked eye is always safe.", "Un eclipse lunar ocurre en luna llena, cuando la Tierra está justo entre el Sol y la Luna. La sombra de la Tierra oscurece la Luna, y puede volverse de un rojo llamativo durante unas horas. La NASA dice que verlo a simple vista siempre es seguro."), ()),
        (x("The two parts of a shadow", "Las dos partes de una sombra"), x("The Moon's shadow has an umbra, where the Sun is fully blocked, and a fainter penumbra, where it is only partly blocked. In the umbra the sky darkens and the corona, the Sun's upper atmosphere, shows as a halo.", "La sombra de la Luna tiene una umbra, donde el Sol queda totalmente tapado, y una penumbra más tenue, donde solo queda tapado en parte. En la umbra el cielo se oscurece y la corona, la atmósfera superior del Sol, se ve como un halo."), ()),
        (x("A ring of sunlight", "Un anillo de luz"), x("The Sun is about 400 times wider than the Moon and about 400 times farther away, so they look nearly the same size. When the Moon is near its farthest point it looks smaller and leaves a bright ring, an annular eclipse.", "El Sol es unas 400 veces más ancho que la Luna y está unas 400 veces más lejos, así que se ven casi del mismo tamaño. Cuando la Luna está cerca de su punto más lejano se ve más pequeña y deja un anillo brillante, un eclipse anular."), ()),
        (x("Not every month", "No cada mes"), x("The Moon's orbit is tilted about 5 degrees, so at most new moons its shadow misses Earth. Solar eclipses happen in an eclipse season, a window of 31 to 37 days that comes back every 173.3 days.", "La órbita de la Luna está inclinada unos 5 grados, así que en casi todas las lunas nuevas su sombra no toca la Tierra. Los eclipses solares ocurren en una temporada de eclipses, una ventana de 31 a 37 días que vuelve cada 173.3 días."), ()),
        (x("How long it lasts", "Cuánto dura"), x("Totality means the Moon completely covers the Sun in a solar eclipse. At any one place it lasts a few minutes or less, from 10 seconds to about 7.5 minutes.", "Totalidad significa que la Luna tapa por completo al Sol en un eclipse solar. En un mismo lugar dura unos minutos o menos, de 10 segundos a unos 7.5 minutos."), ())),
       ((x("When does a lunar eclipse happen?", "¿Cuándo ocurre un eclipse lunar?"), (x("At new moon", "En luna nueva"), x("At full moon, with Earth between the Sun and the Moon", "En luna llena, con la Tierra entre el Sol y la Luna"), x("At first quarter", "En cuarto creciente")), 1, x("Earth's shadow dims the Moon at full moon.", "La sombra de la Tierra oscurece la Luna en luna llena.")),
        (x("What is the umbra?", "¿Qué es la umbra?"), (x("The faint outer shadow", "La sombra tenue exterior"), x("The part of the shadow where the Sun is fully blocked", "La parte de la sombra donde el Sol queda totalmente tapado"), x("The Sun's halo", "El halo del Sol")), 1, x("The umbra is where the Sun is fully blocked. The penumbra is the fainter part.", "La umbra es donde el Sol queda totalmente tapado. La penumbra es la parte más tenue.")),
        (x("Why are there not solar eclipses every month?", "¿Por qué no hay eclipses solares cada mes?"), (x("The Moon's orbit is tilted about 5 degrees", "La órbita de la Luna está inclinada unos 5 grados"), x("The Moon is too small to make a shadow", "La Luna es muy pequeña para hacer sombra"), x("Earth's shadow only appears in summer", "La sombra de la Tierra solo aparece en verano")), 0, x("The tilt means the shadow misses Earth at most new moons.", "La inclinación hace que la sombra no toque la Tierra en casi todas las lunas nuevas."))),
       (EC, TY, GE, FQ, GL, TL)),
    _l("eclipse-safe", x("Watching a solar eclipse safely", "Cómo ver un eclipse solar con seguridad"),
       x("Looking at the Sun can hurt your eyes, so these are NASA's rules for doing it safely.", "Mirar al Sol puede dañar tus ojos, así que estas son las reglas de la NASA para hacerlo con seguridad."),
       ((x("Not sunglasses", "No son lentes de sol"), x("Eclipse glasses are not regular sunglasses. Ordinary sunglasses are unsafe for looking at the Sun, however dark they are.", "Los lentes para eclipses no son lentes de sol comunes. Los lentes de sol comunes no son seguros para mirar al Sol, por más oscuros que sean."), ()),
        (x("The standard", "La norma"), x("Safe solar viewers should meet the ISO 12312 2 international standard. NASA does not approve any particular brand.", "Los visores solares seguros deben cumplir la norma internacional ISO 12312 2. La NASA no aprueba ninguna marca en particular."), ()),
        (x("Check before each use", "Revísalos antes de cada uso"), x("Inspect your glasses or viewers every time, and throw away any that are damaged. Watch children while they use them.", "Revisa tus lentes o visores cada vez, y tira los que estén dañados. Supervisa a los niños mientras los usan."), ()),
        (x("Never with optics", "Nunca con instrumentos"), x("Eclipse glasses are not made for use with cameras, binoculars or telescopes, which need their own solar filter on the front. Never look at the Sun through them, even with eclipse glasses on, because without a proper front filter it can cause severe eye injury.", "Los lentes para eclipses no están hechos para usarse con cámaras, binoculares ni telescopios, que necesitan su propio filtro solar en la parte delantera. Nunca mires al Sol a través de ellos, ni siquiera con lentes para eclipses puestos, porque sin un filtro frontal adecuado puede causar una lesión grave en los ojos."), ()),
        (x("Only totality is different", "Solo la totalidad es distinta"), x("It is safe to look without protection only during totality, when the Moon completely covers the Sun. If any of the Sun is still visible through your glasses, it is not totality, and you must put the glasses back on the moment bright sunlight returns. Partial and annular eclipses have no totality, so you need protection the whole time.", "Es seguro mirar sin protección solo durante la totalidad, cuando la Luna tapa por completo al Sol. Si todavía ves parte del Sol a través de tus lentes, no es la totalidad, y debes volver a ponértelos en cuanto regrese la luz brillante. Los eclipses parciales y anulares no tienen totalidad, así que necesitas protección todo el tiempo."), ()),
        (x("An indirect way", "Una forma indirecta"), x("Pinhole projection is a safe way to view. Stand with the Sun at your back and look at the projected image, never at the Sun through the pinhole. The Sun stays very bright even in partial phases, so wear sunscreen, a hat and protective clothing.", "La proyección con un agujero pequeño es una forma segura de verlo. Párate con el Sol a tu espalda y mira la imagen proyectada, nunca al Sol a través del agujero. El Sol sigue siendo muy brillante incluso en las fases parciales, así que usa protector solar, sombrero y ropa que te proteja."), ())),
       ((x("Are ordinary sunglasses safe for looking at the Sun?", "¿Los lentes de sol comunes son seguros para mirar al Sol?"), (x("Yes, if they are dark enough", "Sí, si son bastante oscuros"), x("No, however dark they are", "No, por más oscuros que sean"), x("Yes, for a short time", "Sí, por poco tiempo")), 1, x("Ordinary sunglasses are unsafe, however dark they are.", "Los lentes de sol comunes no son seguros, por más oscuros que sean.")),
        (x("What standard should safe solar viewers meet?", "¿Qué norma deben cumplir los visores solares seguros?"), (x("ISO 12312 2", "ISO 12312 2"), x("Any standard for sunglasses", "Cualquier norma de lentes de sol"), x("A brand approved by NASA", "Una marca aprobada por la NASA")), 0, x("They should meet ISO 12312 2. NASA does not approve any brand.", "Deben cumplir la norma ISO 12312 2. La NASA no aprueba ninguna marca.")),
        (x("When is it safe to look at the Sun without protection?", "¿Cuándo es seguro mirar al Sol sin protección?"), (x("During any partial phase", "En cualquier fase parcial"), x("When the Sun is low", "Cuando el Sol está bajo"), x("Only during totality, when the Moon completely covers the Sun", "Solo durante la totalidad, cuando la Luna tapa por completo al Sol")), 2, x("Only totality is safe, and partial and annular eclipses have none.", "Solo la totalidad es segura, y los eclipses parciales y anulares no la tienen."))),
       (SF,)),
)

GLOSSARY = (
    ("Phase", "phases-why", 1, "Fase"),
    ("Tidally locked", "phases-face", 1, "Acoplada por marea"),
    ("Umbra", "eclipse-how", 2, "Umbra"),
    ("Penumbra", "eclipse-how", 2, "Penumbra"),
    ("Eclipse season", "eclipse-how", 4, "Temporada de eclipses"),
    ("Totality", "eclipse-how", 5, "Totalidad"),
)

ES["Moon phases and eclipses"] = "Fases lunares y eclipses"
ES["Why the Moon changes shape, why we see only one side, how eclipses happen and how to watch the Sun safely, in the words of NASA."] = "Por qué la Luna cambia de forma, por qué solo vemos un lado, cómo ocurren los eclipses y cómo mirar el Sol con seguridad, con las palabras de la NASA."
UI_ES = {"Moon phases and eclipses": "Fases lunares y eclipses"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Moon phases and eclipses lessons (academy_eclipses.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-eclipses.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
