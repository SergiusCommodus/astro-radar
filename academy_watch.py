"""Astro Academy, topic 9: Watch a launch like a pro (/academy/<slug>/, Spanish from es_site.py). Four lessons of 4 or 5 short steps, a three question quiz and a
badge kept only in this browser; each ends on the next real launch and a link to the Go watch guides. Every fact is on a NASA, NOAA or CDC page (and the Kennedy
Space Center Visitor Complex's own page, which the step names) listed under Sources, read on the day in academy_lessons.CHECKED (research and gaps:
docs/ACADEMY.md, docs/research_watching.json). Plainly missing, so not written: a NASA page about photographing a launch with a phone (the photo lesson uses
NASA's night sky guide and says so), SpaceX's webcast timing and telemetry, and the booster landing sonic boom. Our own words; no hyphens in copy.
x(english, spanish) keeps each string beside its Spanish; the Spanish file is made from ES (`python3 academy_watch.py --es`)."""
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
KSC = src("NASA Kennedy: see a launch up close", "NASA Kennedy: ver un lanzamiento de cerca", "https://www.nasa.gov/kennedy/see-a-launch-up-close")
VIS = src("Kennedy Space Center Visitor Complex: how to prepare to see a launch", "Complejo de Visitantes del Centro Espacial Kennedy: cómo prepararse para ver un lanzamiento", "https://www.kennedyspacecenter.com/launches-and-events/see-a-launch/how-to-prepare/")
WAL = src("NASA Wallops: view a launch from the Visitor Center", "NASA Wallops: ver un lanzamiento desde el Centro de Visitantes", "https://www.nasa.gov/wallops/visitor-center/view-a-launch-from-nasa-wallops-visitor-center/")
CDCH = src("CDC: about heat and your health", "CDC: el calor y tu salud", "https://www.cdc.gov/heat-health/about/index.html")
CDCS = src("CDC: skin cancer prevention", "CDC: prevención del cáncer de piel", "https://www.cdc.gov/skin-cancer/prevention/index.html")
NIGHT = src("NASA: how to photograph a meteor shower (night sky tips)", "NASA: cómo fotografiar una lluvia de meteoros (consejos para el cielo nocturno)", "https://science.nasa.gov/solar-system/how-to-photograph-a-meteor-shower/")
CDOWN = src("NASA: the Artemis II launch countdown", "NASA: la cuenta regresiva del lanzamiento de Artemis II", "https://www.nasa.gov/general/nasa-releases-artemis-ii-moon-mission-launch-countdown/")
MAXQ = src("NASA Commercial Crew: rocket reaches Max Q", "NASA Commercial Crew: el cohete llega a Max Q", "https://www.nasa.gov/blogs/commercialcrew/2026/10/01/rocket-reaches-max-q-5/")
MECO = src("NASA Commercial Crew: Max Q, main engine cutoff and stage separation", "NASA Commercial Crew: Max Q, apagado del motor principal y separación de etapas", "https://www.nasa.gov/blogs/commercialcrew/2026/02/13/crew-12-max-q-main-engine-cutoff-stage-separation/")
CREW13 = src("NASA Commercial Crew: live coverage of Crew 13", "NASA Commercial Crew: cobertura en vivo de Crew 13", "https://www.nasa.gov/blogs/commercialcrew/2026/10/01/live-broadcast-coverage-of-nasas-spacex-crew-13-mission-begins/")
NOAA = src("NOAA: determining the distance to a thunderstorm (sound and distance)", "NOAA: cómo calcular la distancia a una tormenta (sonido y distancia)", "https://www.noaa.gov/jetstream/lightning/sound-of-thunder/learning-lesson-determining-distance-to-thunderstorm")

DIAGRAMS = {
    "watch-bring": ('<path d="M40 320 H320" stroke="currentColor" stroke-width="2" opacity=".35"/><g data-from="1"><circle cx="90" cy="120" r="24" ' + S + '/><path d="M90 80 V70 M90 170 V160 M50 120 H40 M130 120 H140" ' + S + '/></g>'
                    '<g data-from="2"><path d="M180 300 L200 240 H260 L280 300Z" ' + S + '/></g><g data-from="3"><rect x="110" y="250" width="40" height="50" rx="6" ' + S + '/></g>'),
    "watch-photo": ('<path d="M40 330 H320" stroke="currentColor" stroke-width="2" opacity=".35"/><g data-from="1"><path d="M180 330 L140 250 M180 330 L220 250 M180 330 L180 250" ' + S + '/><rect x="150" y="200" width="60" height="50" rx="8" ' + S + '/></g>'
                    '<g data-from="2"><circle cx="180" cy="225" r="14" ' + S + '/></g><g data-from="3"><path d="M120 90 L240 90" class="arc dash" ' + S + '/><circle cx="260" cy="90" r="6" class="dot"/></g>'),
    "watch-numbers": ('<g data-from="1"><rect x="80" y="110" width="200" height="80" rx="10" ' + S + '/><path d="M110 150 H170 M200 150 H250" ' + S + '/></g>'
                      '<g data-from="2"><path d="M60 300 V240 M100 300 V210 M140 300 V180 M180 300 V150" ' + S + '/></g><g data-from="4"><circle cx="270" cy="230" r="8" class="dot"/></g>'),
    "watch-sound": ('<path d="M40 320 H320" stroke="currentColor" stroke-width="2" opacity=".35"/><g data-from="1"><path d="M60 300 V200" class="arc" ' + S + '/></g>'
                    '<g data-from="2"><path d="M100 200 C140 160 140 240 100 200 M130 200 C190 140 190 260 130 200" ' + S + '/></g><g data-from="4"><path d="M250 320 V230 M240 240 L250 230 L260 240" ' + S + '/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "watch-bring", "title": x("What to bring", "Qué llevar"),
     "intro": x("A launch day can be long, hot and crowded. This is the packing list the places that host viewers give.", "Un día de lanzamiento puede ser largo, caluroso y concurrido. Esta es la lista de lo que recomiendan los lugares que reciben espectadores."),
     "steps": (
         (x("The list from Kennedy", "La lista del Kennedy"), x("NASA Kennedy suggests sun protection and insect repellent. Bring water in plastic bottles, soft coolers and binoculars. Bring blankets or folding chairs. For early or evening launches, bring a flashlight or headlamp.", "NASA Kennedy sugiere protección solar, repelente de insectos, neveras blandas, agua en botellas de plástico, binoculares, mantas o sillas plegables y una linterna o lámpara frontal para lanzamientos de madrugada o de noche."), ()),
         (x("Arrive early", "Llega temprano"), x("NASA Kennedy says to arrive early because many people are expected. Leave home early to get through heavy traffic before and after the launch. NASA Wallops says traffic can back up for miles on big launch days.", "NASA Kennedy dice que hay que llegar temprano porque se espera mucha asistencia, y salir de casa con tiempo para el tráfico más pesado antes y después del lanzamiento. NASA Wallops dice que el tráfico puede acumularse por millas en los días de grandes lanzamientos."), ()),
         (x("Bag and phone", "Bolso y teléfono"), x("The Kennedy Space Center Visitor Complex says to allow extra time. Traffic, parking, entry and the bag search all take a while. Save a screenshot of your ticket barcode in case phone reception is poor.", "El Complejo de Visitantes del Centro Espacial Kennedy dice que hay que dejar tiempo extra para el tráfico, el estacionamiento, la entrada y la revisión de bolsos, y guardar una captura del código de barras de tu boleto por si la señal del teléfono es mala."), ()),
         (x("Heat and sun", "Calor y sol"), x("The CDC says to keep a water bottle with you and take breaks in the shade. Know the signs of overheating: cramps, heavy sweating, dizziness, headache, weakness and nausea. When the UV Index is 3 or higher, use shade, covering clothes, a wide brimmed hat, sunglasses and sunscreen of SPF 15 or higher.", "Los CDC aconsejan llevar una botella de agua, descansar a la sombra y conocer las señales de sobrecalentamiento: calambres, sudor abundante, mareo, dolor de cabeza, debilidad y náuseas. Cuando el índice UV es 3 o más aconsejan sombra, ropa que cubra, sombrero de ala ancha, gafas de sol y protector solar de FPS 15 o más."), ()),
     ),
     "quiz": (
         (x("What does NASA Kennedy suggest for an evening launch?", "¿Qué sugiere NASA Kennedy para un lanzamiento de noche?"), (x("A flashlight or headlamp", "Una linterna o lámpara frontal"), x("A heavy glass water bottle", "Una botella de agua de vidrio pesada"), x("A big hard plastic cooler", "Una hielera grande de plástico duro")), 0, x("It lists a flashlight or headlamp for early or evening launches.", "Indica una linterna o lámpara frontal para lanzamientos de madrugada o de noche.")),
         (x("Why arrive early?", "¿Por qué llegar temprano?"), (x("Crowds and traffic are heavy", "Hay mucha gente y mucho tráfico"), x("The rocket leaves much earlier", "El cohete sale mucho antes"), x("The gates always close at noon", "Las puertas siempre cierran al mediodía")), 0, x("NASA says attendance is expected to be high and traffic heavy.", "La NASA dice que se espera mucha asistencia y tráfico pesado.")),
         (x("What does the CDC advise for the sun?", "¿Qué aconsejan los CDC para el sol?"), (x("Shade, a hat and sunscreen", "Sombra, un sombrero y protector solar"), x("Nothing, the sun is no concern", "Nada, el sol no es un problema"), x("Only a thick coat and gloves", "Solo un abrigo grueso y guantes")), 0, x("It advises shade, covering clothes, a wide brimmed hat, sunglasses and sunscreen.", "Aconsejan sombra, ropa que cubra, sombrero de ala ancha, gafas de sol y protector solar.")),
     ),
     "sources": (KSC, VIS, WAL, CDCH, CDCS), "also": ()},
    {"slug": "watch-photo", "title": x("Photographing a launch", "Fotografiar un lanzamiento"),
     "intro": x("Honest note first: we found no NASA page on photographing a launch with a phone. These tips are NASA's for night sky photos, which apply to a launch at night.", "Una nota honesta primero: no encontramos ninguna página de la NASA sobre fotografiar un lanzamiento con un teléfono. Estos consejos son los de la NASA para fotos del cielo nocturno, que sirven para un lanzamiento de noche."),
     "steps": (
         (x("Keep it steady", "Mantén la cámara firme"), x("NASA's night photography guide says a heavy tripod reduces shake from wind and footsteps, and sandbags on the tripod feet add stability. NASA Kennedy also lists cameras with tripods among things to bring to a launch.", "La guía de fotografía nocturna de la NASA dice que un trípode pesado reduce las sacudidas del viento y de los pasos, y que los sacos de arena en las patas del trípode dan más estabilidad. NASA Kennedy también incluye cámaras con trípodes entre lo que llevar a un lanzamiento."), ()),
         (x("Focus on infinity", "Enfoca al infinito"), x("NASA says autofocus struggles at night. Setting focus to infinity gets you close, then take test shots and zoom in on a star to fine tune.", "La NASA dice que el enfoque automático falla de noche. Poner el enfoque en infinito te acerca, y luego haz tomas de prueba y amplía una estrella para afinarlo."), ()),
         (x("How long to expose", "Cuánto exponer"), x("NASA's 500 rule: divide 500 by the lens focal length in millimetres to get the longest exposure in seconds before stars blur into trails. A 20 millimetre lens gives about 25 seconds.", "La regla de 500 de la NASA: divide 500 entre la distancia focal del lente en milímetros para obtener la exposición más larga, en segundos, antes de que las estrellas se vuelvan rayas. Un lente de 20 milímetros da unos 25 segundos."), ()),
         (x("Go wide, change one thing", "Gran angular, un cambio a la vez"), x("NASA recommends a wide angle lens for night sky shots because it covers more sky, and changing only one camera setting at a time when adjusting.", "La NASA recomienda un lente gran angular para fotos del cielo nocturno porque abarca más cielo, y cambiar solo un ajuste de la cámara a la vez al regular."), ()),
     ),
     "quiz": (
         (x("What does NASA say helps a night photo stay sharp?", "¿Qué dice la NASA que ayuda a que una foto nocturna salga nítida?"), (x("A heavy tripod", "Un trípode pesado"), x("Shaking the camera", "Mover la cámara"), x("A flash", "Un flash")), 0, x("A heavy tripod reduces shake from wind and footsteps.", "Un trípode pesado reduce las sacudidas del viento y de los pasos.")),
         (x("Where should you set focus at night?", "¿Dónde conviene poner el enfoque de noche?"), (x("Infinity, then fine tune", "En infinito, y luego afinar"), x("As close as the lens allows", "Lo más cerca que permita el lente"), x("Autofocus, never touch it", "Autoenfoque, sin tocarlo nunca")), 0, x("Infinity gets you close, then you fine tune on a star.", "El infinito te acerca, y luego afinas con una estrella.")),
         (x("What does the 500 rule give?", "¿Qué da la regla de 500?"), (x("Longest exposure before trails", "La exposición más larga antes de que haya estelas"), x("The cost of a camera lens", "El costo de un lente de cámara"), x("The distance to the launch pad", "La distancia a la plataforma de lanzamiento")), 0, x("Divide 500 by the focal length in millimetres to get seconds.", "Divide 500 entre la distancia focal en milímetros para obtener segundos.")),
     ),
     "sources": (NIGHT, KSC), "also": ()},
    {"slug": "watch-numbers", "title": x("Reading the countdown and the callouts", "Leer la cuenta regresiva y los avisos"),
     "intro": x("A webcast is full of short words and numbers. This is what NASA says the main ones mean.", "Una transmisión está llena de palabras y cifras cortas. Esto es lo que la NASA dice que significan las principales."),
     "steps": (
         (x("L minus and T minus", "L menos y T menos"), x("NASA explains that L minus shows how far liftoff is in hours and minutes, while T minus tracks a sequence of events built into the countdown.", "La NASA explica que L menos muestra cuánto falta para el despegue en horas y minutos, mientras que T menos sigue una secuencia de eventos incluida en la cuenta regresiva."), ("t-minus",)),
         (x("Planned holds", "Pausas planificadas"), x("Planned holds let the team hit a precise launch window. During a planned hold the T clock stops while the L clock keeps running.", "Las pausas planificadas permiten al equipo cumplir una ventana de lanzamiento precisa. Durante una pausa planificada el reloj T se detiene mientras el reloj L sigue corriendo."), ("hold",)),
         (x("The terminal count", "La cuenta terminal"), x("The terminal count begins at T minus 10 minutes. Holds between T minus 6 minutes and 1 minute 30 seconds can last up to 3 minutes; longer ones send the count back to T minus 10.", "La cuenta terminal comienza a T menos 10 minutos. Las pausas entre T menos 6 minutos y 1 minuto 30 segundos pueden durar hasta 3 minutos; las más largas devuelven la cuenta a T menos 10."), ()),
         (x("Max Q", "Max Q"), x("Max Q is the point of peak aerodynamic stress, while the rocket climbs through the thick lower atmosphere and the air pushing on it is strongest.", "Max Q es el punto de mayor esfuerzo aerodinámico, cuando el cohete sube por la atmósfera baja y densa y el aire que lo empuja es más fuerte."), ("max-q",)),
         (x("Cutoff and separation", "Apagado y separación"), x("NASA's launch blog describes the next calls: first stage main engine cutoff, called MECO, then the first and second stages separate, then the second stage engine ignites.", "El blog de lanzamientos de la NASA describe los avisos siguientes: el apagado del motor principal de la primera etapa, llamado MECO, luego la separación de la primera y la segunda etapa, y luego el encendido del motor de la segunda etapa."), ("meco", "staging")),
     ),
     "quiz": (
         (x("What stops during a planned hold?", "¿Qué se detiene durante una pausa planificada?"), (x("The T clock", "El reloj T"), x("The L clock", "El reloj L"), x("Both clocks", "Ambos relojes")), 0, x("The T clock stops while the L clock keeps running.", "El reloj T se detiene mientras el reloj L sigue corriendo.")),
         (x("What is Max Q?", "¿Qué es Max Q?"), (x("Moment of peak aerodynamic stress", "El momento de mayor estrés aerodinámico"), x("The moment the engines first light", "El momento en que se encienden los motores"), x("The point the rocket reaches orbit", "El punto en que el cohete llega a órbita")), 0, x("It is the peak aerodynamic stress on the way up.", "Es el esfuerzo aerodinámico máximo durante el ascenso.")),
         (x("What comes right after MECO?", "¿Qué viene justo después de MECO?"), (x("The stages separate", "Las etapas se separan"), x("Liftoff", "El despegue"), x("The countdown starts", "Empieza la cuenta regresiva")), 0, x("After MECO the first and second stages separate.", "Después de MECO se separan la primera y la segunda etapa.")),
     ),
     "sources": (CDOWN, MAXQ, MECO, CREW13), "also": ()},
    {"slug": "watch-sound", "title": x("Sound and staying safe", "El sonido y la seguridad"),
     "intro": x("You see liftoff first and hear it later. And some places near a pad are closed on purpose.", "Ves el despegue primero y lo oyes después. Y algunos lugares cerca de una plataforma están cerrados a propósito."),
     "steps": (
         (x("Flash first, noise later", "Primero el destello, luego el ruido"), x("NOAA says sound travels about one mile every 5 seconds, or one kilometre every 3 seconds, and calls that a good approximation although speed varies with temperature. So a launch seen from a few miles away arrives as a flash first and noise later.", "NOAA dice que el sonido viaja una milla cada 5 segundos, o un kilómetro cada 3 segundos, y lo llama una buena aproximación aunque la velocidad varía con la temperatura. Así, un lanzamiento visto a pocas millas llega primero como un destello y después como ruido."), ("sound-delay",)),
         (x("Follow directions", "Sigue las indicaciones"), x("NASA Kennedy says to follow directions from security, police or emergency personnel, obey road signs, and not pull off alongside the road.", "NASA Kennedy dice que hay que seguir las indicaciones de seguridad, policía o personal de emergencia, obedecer las señales de tránsito y no detenerse a un lado del camino."), ()),
         (x("Closed areas", "Áreas cerradas"), x("NASA Kennedy says mariners and pilots can call a hotline about launch hazard areas, and the Coast Guard broadcasts restrictions on Marine Band Channel 16. NASA Wallops says no one may park or stand in front of closed gates before or during the event.", "NASA Kennedy dice que los marineros y pilotos pueden llamar a una línea sobre las áreas de riesgo del lanzamiento, y que la Guardia Costera transmite las restricciones por el canal 16 de la banda marina. NASA Wallops dice que nadie puede estacionarse ni quedarse frente a las puertas cerradas antes o durante el evento."), ()),
         (x("What not to bring", "Qué no llevar"), x("The Visitor Complex expects a bag search, allows only soft sided coolers, and bans hard coolers, glass bottles and alcohol. NASA Wallops bans tents and stakes, and keeps coolers and large bags in the vehicle at big launches.", "El Complejo de Visitantes revisa los bolsos, solo permite neveras blandas y prohíbe neveras rígidas, botellas de vidrio y alcohol. NASA Wallops prohíbe carpas y estacas, y deja las neveras y los bolsos grandes en el vehículo en los grandes lanzamientos."), ()),
     ),
     "quiz": (
         (x("About how long does sound take to travel one mile?", "¿Cuánto tarda el sonido en recorrer una milla?"), (x("About 5 seconds", "Unos 5 segundos"), x("About 5 minutes", "Unos 5 minutos"), x("It is instant", "Es instantáneo")), 0, x("NOAA says about one mile every 5 seconds.", "NOAA dice que una milla cada 5 segundos.")),
         (x("Where should you not park?", "¿Dónde no debes estacionarte?"), (x("Along the road or at closed gates", "A lo largo del camino o ante puertas cerradas"), x("In a marked lot or a nearby garage", "En un estacionamiento marcado o un garaje cercano"), x("Far from the site, in a lot", "Lejos del sitio, en un estacionamiento")), 0, x("NASA says not to pull off alongside the road or stand in front of closed gates.", "La NASA dice que no hay que detenerse a un lado del camino ni quedarse frente a puertas cerradas.")),
         (x("What do you follow at a launch site?", "¿A quién obedeces en un sitio de lanzamiento?"), (x("Directions from security and police", "Las indicaciones de seguridad y policía"), x("Whatever the crowd around you does", "Lo que haga la gente a tu alrededor"), x("Whatever route looks quickest to you", "La ruta que te parezca más rápida")), 0, x("NASA says to follow directions from security, police or emergency personnel.", "La NASA dice que hay que seguir las indicaciones de seguridad, policía o personal de emergencia.")),
     ),
     "sources": (NOAA, KSC, VIS, WAL), "also": ("sound-delay",)},
)

ES["Go watch: places to see a launch"] = "Go watch: lugares para ver un lanzamiento"
ES["What to bring, photographing a launch, reading the countdown, sound and safety."] = "Qué llevar, cómo fotografiar un lanzamiento, cómo leer la cuenta regresiva, el sonido y la seguridad."
UI_ES = {"Watch a launch like a pro": "Ver un lanzamiento como un profesional"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Watch a launch like a pro lessons (academy_watch.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-watch.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
