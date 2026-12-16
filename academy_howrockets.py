"""Astro Academy, topic 3: How rockets work and are built (/academy/<slug>/, Spanish from es_site.py). Six lessons, 5 short steps each (the last has 5), a three
question quiz and a badge kept only in this browser. Every fact is on a NASA, ESA or provider page listed under Sources, read on the day in
academy_lessons.CHECKED (research: docs/ACADEMY.md). Our own words; no hyphens in copy (engine names are written RS 25, RP 1). x(english, spanish) keeps
each string beside its Spanish; the Spanish file is made from ES (`python3 academy_howrockets.py --es`) so the two cannot drift."""
import json
import pathlib
import sys

from academy_apollo_diagrams import timeline

ES = {}


def x(en, es):
    ES[en] = es
    return en


def src(en, es, url):
    ES[en] = es
    return (en, url)


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
GLENN = src("NASA Glenn: Rocket thrust", "NASA Glenn: el empuje de un cohete", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/rocket-thrust/")
PRINC = src("NASA Glenn: Rocket principles", "NASA Glenn: principios de los cohetes", "https://www.grc.nasa.gov/www/k-12/rocket/TRCRocket/rocket_principles.html")
CRS6 = src("NASA: SpaceX CRS 6 press kit (2015)", "NASA: dossier de prensa de SpaceX CRS 6 (2015)", "https://www.nasa.gov/sites/default/files/files/SpaceX_NASA_CRS-6_PressKit-2.pdf")
PROP = src("NASA Glenn: Rocket propulsion systems", "NASA Glenn: sistemas de propulsión de cohetes", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/propulsion-system/")
RS25 = src("NASA: RS 25 engine lineage", "NASA: el linaje del motor RS 25", "https://www.nasa.gov/image-article/rs-25-engine-lineage-of-space-launch-system-powerhouse/")
FFSC = src("NASA: full flow staged combustion test", "NASA: prueba de combustión escalonada de flujo completo", "https://www.nasa.gov/news-release/new-rocket-engine-combustion-cycle-technology-testing-reaches-100-power-level/")
RL10 = src("NASA Spinoff: the RL10 engine", "NASA Spinoff: el motor RL10", "https://spinoff.nasa.gov/Spinoff2018/t_3.html")
F1 = src("NASA: F 1 engine refurbishing", "NASA: renovación del motor F 1", "https://www.nasa.gov/image-article/f-1-engine-refurbishing/")
SLS = src("NASA: Space Launch System reference", "NASA: referencia del Space Launch System", "https://www.nasa.gov/reference/space-launch-system/")
BOOST = src("Northrop Grumman: SLS booster datasheet", "Northrop Grumman: ficha técnica del propulsor del SLS", "https://cdn.northropgrumman.com/-/media/Project/Northrop-Grumman/ngc/what-we-do/events/elkton/sls-booster-datasheet.pdf")
ARI6 = src("ESA: what Ariane 6 is made of", "ESA: de qué está hecho Ariane 6", "https://esa.int/Enabling_Support/Space_Transportation/Ariane/Ariane_6_what_s_it_made_of")
PROM = src("ESA: Prometheus to power future launchers", "ESA: Prometheus impulsará los lanzadores del futuro", "https://www.esa.int/Enabling_Support/Space_Transportation/Prometheus_to_power_future_launchers")
PROM2 = src("ESA: Prometheus reusable rocket engine fires up", "ESA: el motor reutilizable Prometheus se enciende", "https://www.esa.int/articles/about-us/directorates/space-transportation/future-space-transportation/prometheus-reusable-rocket-engine-fires-up-at-improved-test-bench")
STAGE = src("NASA Glenn: Rocket staging", "NASA Glenn: etapas de un cohete", "https://www.grc.nasa.gov/www/k-12/rocket/TRCRocket/balloon_staging.html")
TVC = src("NASA Marshall: SLS thrust vector control", "NASA Marshall: control del vector de empuje del SLS", "https://ntrs.nasa.gov/api/citations/20230001023/downloads/AAS_CSTVC_Overview_01-25-2023.pdf")
GREEN = src("NASA: SLS core stage Green Run overview", "NASA: resumen de la Green Run de la etapa central del SLS", "https://www.nasa.gov/general/sls-core-stage-green-run-testing-overview/")
PIECE = src("NASA: building the SLS core stage", "NASA: construcción de la etapa central del SLS", "https://www.nasa.gov/humans-in-space/piece-by-piece-building-space-launch-systems-core-stage/")
HOT = src("NASA: core stage hot fire test", "NASA: prueba de encendido de la etapa central", "https://www.nasa.gov/news-release/nasa-mega-moon-rocket-passes-key-test-readies-for-launch/")
ROLL = src("NASA: Artemis II reaches the launch pad", "NASA: Artemis II llega a la plataforma de lanzamiento", "https://www.nasa.gov/blogs/missions/2026/01/17/nasas-moonbound-artemis-ii-rocket-reaches-launch-pad/")
WDR = src("NASA: Artemis II wet dress rehearsal", "NASA: ensayo general con carga de combustible de Artemis II", "https://www.nasa.gov/blogs/missions/2026/02/03/artemis-ii-wet-dress-rehearsal-test-terminated-at-t-515/")

R = '<path d="M0 -46 C9 -34 10 -14 10 20 H-10 C-10 -14 -9 -34 0 -46Z" ' + S + '/>'


def rk(x0, y0, k=1.0):
    return f'<g transform="translate({x0} {y0}) scale({k})">{R}<path d="M-10 6 L-18 24 L-10 20 M10 6 L18 24 L10 20" {S}/></g>'


DIAGRAMS = {
    "rocket-thrust": (
        '<path d="M40 320 H320" stroke="currentColor" stroke-width="2" opacity=".35"/>' + rk(180, 140, 1.8) +
        '<g data-from="2"><path d="M165 224 V292 M180 224 V300 M195 224 V292" class="fl" ' + S + '/></g>'
        '<g data-from="3"><path d="M270 120 V60 M258 74 L270 60 L282 74" ' + S + '/><path d="M90 240 V300 M78 286 L90 300 L102 286" ' + S + '/></g>'),
    "rocket-engines": (
        '<path d="M140 60 H220 V120 H140Z" ' + S + '/><g data-from="2"><path d="M140 120 C140 160 110 230 100 290 H260 C250 230 220 160 220 120" ' + S + '/></g>'
        '<g data-from="3"><path d="M150 66 L170 100 M190 66 L170 100 M170 66 V110" class="fl" ' + S + '/></g>'
        '<g data-from="4"><path d="M130 310 V340 M230 310 V340 M170 296 V340" class="fl" ' + S + '/></g>'
        '<g data-from="5"><circle cx="300" cy="90" r="14" ' + S + '/><path d="M286 90 H228" ' + S + '/></g>'),
    "rocket-fuels": (
        '<g data-from="1"><rect x="40" y="120" width="50" height="170" rx="10" ' + S + '/></g>'
        '<g data-from="2"><rect x="110" y="120" width="50" height="170" rx="10" ' + S + '/><rect x="110" y="200" width="50" height="90" rx="10" fill="currentColor" opacity=".25"/></g>'
        '<g data-from="3"><rect x="180" y="120" width="50" height="170" rx="10" ' + S + '/><rect x="180" y="170" width="50" height="120" rx="10" fill="currentColor" opacity=".25"/></g>'
        '<g data-from="4"><rect x="250" y="120" width="50" height="170" rx="25" ' + S + '/><rect x="250" y="120" width="50" height="170" rx="25" fill="currentColor" opacity=".35"/></g>'),
    "rocket-stages": (
        '<g data-from="1">' + rk(180, 170, 1.7) + '</g>'
        '<g data-from="2"><path d="M130 256 H230" ' + S + '/></g>'
        '<g data-from="3"><path d="M150 300 L180 350 L210 300" class="fl" ' + S + '/></g>'
        '<g data-from="4"><path d="M120 120 C130 80 150 56 180 56 C210 56 230 80 240 120" ' + S + '/></g>'),
    "rocket-steering": (
        '<path d="M180 40 C190 70 192 130 192 210 H168 C168 130 170 70 180 40Z" ' + S + '/>'
        '<g data-from="2"><path d="M168 210 L150 250 L172 232 M192 210 L210 250 L188 232" ' + S + '/></g>'
        '<g data-from="3"><path d="M174 236 L150 300 M186 236 L214 300" class="fl" ' + S + '/><path d="M240 160 A70 70 0 0 1 240 240 M228 238 L240 242 L244 230" ' + S + '/></g>'
        '<g data-from="4"><rect x="168" y="90" width="24" height="24" rx="4" ' + S + '/></g>'),
    "rocket-building": timeline(("1", "2", "3", "4", "5")),
}
LABELS = ("1", "2", "3", "4", "5")
for _n in LABELS:
    ES[_n] = _n

LESSONS = (
    {"slug": "rocket-thrust", "title": x("Thrust: how a rocket pushes", "Empuje: cómo empuja un cohete"),
     "intro": x("A rocket flies by throwing something away very fast. Here is why that moves it, even where there is no air.", "Un cohete vuela lanzando algo muy rápido hacia atrás. Aquí está por qué eso lo mueve, incluso donde no hay aire."),
     "steps": (
         (x("Action and reaction", "Acción y reacción"), x("Newton's third law says every action has an equal and opposite reaction. A rocket throws hot gas out of its engine, and the gas pushes the rocket the other way.", "La tercera ley de Newton dice que toda acción tiene una reacción igual y opuesta. Un cohete lanza gas caliente por su motor, y el gas empuja al cohete en sentido contrario."), ()),
         (x("The push is called thrust", "El empuje se llama thrust"), x("NASA Glenn says thrust depends on how much propellant flows through the engine each second, how fast the exhaust leaves, and the pressure at the nozzle exit.", "NASA Glenn dice que el empuje depende de cuánto propelente pasa por el motor cada segundo, de la velocidad con que sale el escape y de la presión a la salida de la tobera."), ()),
         (x("It works without air", "Funciona sin aire"), x("A rocket carries its own oxidizer, the part that lets fuel burn, so it can make thrust in a vacuum. Propellers and jet engines need air and cannot work in space.", "Un cohete lleva su propio oxidante, lo que permite que el combustible arda, así que puede producir empuje en el vacío. Las hélices y los motores a reacción necesitan aire y no funcionan en el espacio."), ("orbit",)),
         (x("Thrust against weight", "Empuje contra peso"), x("To leave the ground, the engine's thrust must be greater than the rocket's weight pulling down. In space even a small thrust can change the direction a rocket is going.", "Para despegar, el empuje del motor debe ser mayor que el peso del cohete que tira hacia abajo. En el espacio incluso un empuje pequeño puede cambiar la dirección del cohete."), ()),
         (x("More push higher up", "Más empuje más arriba"), x("Thrust changes with altitude. In NASA's 2015 press kit for a Falcon 9 flight, the first stage made about 1.3 million pounds of thrust at sea level and about 1.5 million pounds in the vacuum of space.", "El empuje cambia con la altura. En el dossier de prensa de la NASA de 2015 para un vuelo del Falcon 9, la primera etapa daba unas 1,3 millones de libras de empuje al nivel del mar y unas 1,5 millones en el vacío del espacio."), ("booster",)),
     ),
     "quiz": (
         (x("Why does a rocket move forward?", "¿Por qué avanza un cohete?"), (x("The gas it throws out pushes it the other way", "El gas que lanza lo empuja en sentido contrario"), x("It pushes against the air", "Empuja contra el aire"), x("Gravity pulls it up", "La gravedad lo jala hacia arriba")), 0, x("Every action has an equal and opposite reaction, so the exhaust pushes the rocket the other way.", "Toda acción tiene una reacción igual y opuesta, así que el escape empuja al cohete en sentido contrario.")),
         (x("Can a rocket make thrust in a vacuum?", "¿Puede un cohete producir empuje en el vacío?"), (x("No, it needs air", "No, necesita aire"), x("Yes, it carries its own oxidizer", "Sí, lleva su propio oxidante"), x("Only with a propeller", "Solo con una hélice")), 1, x("A rocket carries what it needs to burn its fuel, so it does not need air.", "Un cohete lleva lo necesario para quemar su combustible, así que no necesita aire.")),
         (x("What must be true for a rocket to lift off?", "¿Qué debe cumplirse para que un cohete despegue?"), (x("Its thrust must be greater than its weight", "Su empuje debe ser mayor que su peso"), x("Its tanks must be empty", "Sus tanques deben estar vacíos"), x("It must wait for daylight", "Debe esperar a la luz del día")), 0, x("If thrust is greater than weight, the rocket accelerates upward.", "Si el empuje es mayor que el peso, el cohete acelera hacia arriba.")),
     ),
     "sources": (GLENN, PRINC, CRS6), "also": ()},
    {"slug": "rocket-engines", "title": x("Engines: chamber, nozzle and cycles", "Motores: cámara, tobera y ciclos"),
     "intro": x("A liquid engine is a place where fuel and oxygen burn, and a bell that turns the hot gas into thrust.", "Un motor líquido es un lugar donde arden combustible y oxígeno, y una campana que convierte el gas caliente en empuje."),
     "steps": (
         (x("Two liquids, stored apart", "Dos líquidos, guardados por separado"), x("In a liquid rocket the fuel and the oxidizer are kept in separate tanks. They are only mixed and burned inside the combustion chamber.", "En un cohete líquido el combustible y el oxidante se guardan en tanques separados. Solo se mezclan y arden dentro de la cámara de combustión."), ()),
         (x("The nozzle speeds up the gas", "La tobera acelera el gas"), x("The hot exhaust leaves the chamber through a nozzle, a bell shaped opening that makes the gas move faster and so makes thrust.", "El escape caliente sale de la cámara por una tobera, una abertura con forma de campana que hace que el gas se mueva más rápido y así produce empuje."), ()),
         (x("Gas generator cycle: Merlin", "Ciclo de generador de gas: Merlin"), x("The Merlin 1D engine on Falcon 9 uses a gas generator cycle. One turbopump feeds liquid oxygen and kerosene to the engine, and the kerosene also cools the chamber and nozzle.", "El motor Merlin 1D del Falcon 9 usa un ciclo de generador de gas. Una turbobomba lleva oxígeno líquido y queroseno al motor, y el queroseno también enfría la cámara y la tobera."), ()),
         (x("Staged combustion: RS 25", "Combustión escalonada: RS 25"), x("The RS 25 burns liquid hydrogen and liquid oxygen. NASA calls it the most high performance staged combustion engine in the world. Four of them power the core stage of the Space Launch System.", "El RS 25 quema hidrógeno líquido y oxígeno líquido. La NASA lo llama el motor de combustión escalonada de mayor rendimiento del mundo. Cuatro de ellos impulsan la etapa central del Space Launch System."), ()),
         (x("Expander cycle: RL10", "Ciclo expansor: RL10"), x("In the RL10, cold liquid hydrogen cools the chamber and nozzle, turns to gas, and the expanding gas spins the pump turbine. It first flew in 1963 and can restart up to seven times in one mission.", "En el RL10, el hidrógeno líquido frío enfría la cámara y la tobera, se vuelve gas, y el gas en expansión hace girar la turbina de la bomba. Voló por primera vez en 1963 y puede reencenderse hasta siete veces en una misión."), ("seco",)),
     ),
     "quiz": (
         (x("Where do the fuel and the oxidizer meet?", "¿Dónde se encuentran el combustible y el oxidante?"), (x("In the tanks", "En los tanques"), x("In the combustion chamber", "En la cámara de combustión"), x("In the nozzle exit", "En la salida de la tobera")), 1, x("They are stored apart and only mixed and burned in the chamber.", "Se guardan por separado y solo se mezclan y arden en la cámara.")),
         (x("What does a nozzle do?", "¿Qué hace una tobera?"), (x("It makes the exhaust move faster", "Hace que el escape se mueva más rápido"), x("It stores the fuel", "Guarda el combustible"), x("It cools the tanks", "Enfría los tanques")), 0, x("The bell shape speeds the gas up, and that makes thrust.", "La forma de campana acelera el gas, y eso produce empuje.")),
         (x("Which engine uses an expander cycle?", "¿Qué motor usa un ciclo expansor?"), (x("Merlin 1D", "Merlin 1D"), x("RL10", "RL10"), x("A solid booster", "Un propulsor sólido")), 1, x("The RL10 uses hydrogen warmed by the engine itself to spin its pump turbine.", "El RL10 usa hidrógeno calentado por el propio motor para hacer girar la turbina de su bomba.")),
     ),
     "sources": (PROP, CRS6, RS25, FFSC, RL10), "also": ()},
    {"slug": "rocket-fuels", "title": x("Fuels: from kerosene to solids", "Combustibles: del queroseno a los sólidos"),
     "intro": x("Rockets burn different propellants. Each choice trades power, storage and simplicity.", "Los cohetes queman distintos propelentes. Cada opción cambia potencia, almacenamiento y sencillez."),
     "steps": (
         (x("Kerosene and liquid oxygen", "Queroseno y oxígeno líquido"), x("Falcon 9 burns liquid oxygen and rocket grade kerosene, called RP 1, in both stages. Saturn V's F 1 engine also burned RP 1, which stays at normal temperatures.", "El Falcon 9 quema oxígeno líquido y queroseno de grado cohete, llamado RP 1, en sus dos etapas. El motor F 1 del Saturn V también quemaba RP 1, que se mantiene a temperaturas normales."), ()),
         (x("Liquid hydrogen and liquid oxygen", "Hidrógeno líquido y oxígeno líquido"), x("This pair gives more thrust per unit of fuel burned than any other, so a rocket can carry less fuel and more payload. Both must be kept super cold. The RL10 upper stage engine uses it.", "Este par da más empuje por unidad de combustible quemado que cualquier otro, así que un cohete puede llevar menos combustible y más carga. Ambos deben mantenerse muy fríos. El motor RL10 de etapa superior lo usa."), ("upper-stage",)),
         (x("Methane and liquid oxygen", "Metano y oxígeno líquido"), x("ESA's Prometheus engine burns liquid oxygen and methane. ESA says methane is widely available and offers high efficiency and simpler operations, and it lowers costs in both the engine and the launcher design.", "El motor Prometheus de la ESA quema oxígeno líquido y metano. La ESA dice que el metano es de fácil acceso, ofrece alta eficiencia y operaciones más sencillas, y reduce costos tanto en el motor como en el diseño del lanzador."), ()),
         (x("Solid propellant", "Propelente sólido"), x("A solid motor is filled in advance, so it needs no pumps or separate tanks. Each segment of an SLS booster holds about 280,000 pounds of propellant that cures for four days.", "Un motor sólido se llena de antemano, así que no necesita bombas ni tanques separados. Cada segmento de un propulsor del SLS lleva unas 280.000 libras de propelente que se cura durante cuatro días."), ("booster",)),
         (x("How much they burn", "Cuánto queman"), x("Each SLS solid booster burns about 1,385,000 pounds of propellant in two minutes, around 5.5 tons every second. The core stage holds 733,000 gallons of liquid hydrogen and oxygen for its eight minute climb.", "Cada propulsor sólido del SLS quema unas 1.385.000 libras de propelente en dos minutos, cerca de 5,5 toneladas por segundo. La etapa central lleva 733.000 galones de hidrógeno y oxígeno líquidos para sus ocho minutos de ascenso."), ()),
     ),
     "quiz": (
         (x("What does Falcon 9 burn?", "¿Qué quema el Falcon 9?"), (x("Liquid hydrogen and oxygen", "Hidrógeno y oxígeno líquidos"), x("Kerosene and liquid oxygen", "Queroseno y oxígeno líquido"), x("A solid propellant", "Un propelente sólido")), 1, x("Both of its stages burn rocket grade kerosene, RP 1, with liquid oxygen.", "Sus dos etapas queman queroseno de grado cohete, RP 1, con oxígeno líquido.")),
         (x("What is an advantage of liquid hydrogen with liquid oxygen?", "¿Qué ventaja tiene el hidrógeno líquido con oxígeno líquido?"), (x("It gives the most thrust per fuel burned", "Da el mayor empuje por combustible quemado"), x("It stays liquid at normal room temperature", "Se mantiene líquido a temperatura ambiente normal"), x("It is stored as a solid block in the tank", "Se guarda como un bloque sólido en el tanque")), 0, x("It gives more thrust per unit of fuel than any other pair, but must be kept super cold.", "Da más empuje por unidad de combustible que cualquier otro par, pero hay que mantenerlo muy frío.")),
         (x("Why does a solid motor need no pumps?", "¿Por qué un motor sólido no necesita bombas?"), (x("The propellant is already inside the case", "El propelente ya está dentro de la carcasa"), x("It burns air taken in from outside the case", "Quema aire que entra desde fuera de la carcasa"), x("It uses a small battery to push the fuel", "Usa una batería pequeña para empujar el combustible")), 0, x("The propellant is mixed and cast in advance, so nothing has to be pumped.", "El propelente se mezcla y se vierte de antemano, así que no hay nada que bombear.")),
     ),
     "sources": (CRS6, F1, RL10, PROM, PROM2, SLS, BOOST), "also": ()},
    {"slug": "rocket-stages", "title": x("Stages: shedding weight on the way up", "Etapas: soltar peso al subir"),
     "intro": x("Almost every rocket drops parts of itself on the way to space. Here is why, and what the parts are.", "Casi todos los cohetes sueltan partes de sí mismos camino al espacio. Aquí está por qué, y cuáles son esas partes."),
     "steps": (
         (x("Why stage at all", "Por qué usar etapas"), x("NASA Glenn explains that an upper stage does not have to carry the empty engines and tanks of the stage below. Once the first stage runs dry it is let go, so the rest climbs higher.", "NASA Glenn explica que una etapa superior no tiene que cargar los motores y tanques vacíos de la etapa de abajo. Cuando la primera etapa se queda sin combustible se suelta, y el resto sube más alto."), ("staging",)),
         (x("Two stages on Falcon 9", "Dos etapas en el Falcon 9"), x("Falcon 9 has nine Merlin engines on the first stage and one vacuum Merlin on the second. SpaceX chose two stages to limit the number of risky separations. It separates with compressed gas, not explosive bolts.", "El Falcon 9 tiene nueve motores Merlin en la primera etapa y un Merlin de vacío en la segunda. SpaceX eligió dos etapas para limitar el número de separaciones arriesgadas. Se separa con gas comprimido, no con tornillos explosivos."), ("meco",)),
         (x("Boosters and a core: SLS", "Propulsores y una etapa central: SLS"), x("The SLS Block 1 stands 322 feet tall and weighs 5.75 million pounds fueled. Its two boosters give over 75 percent of the thrust in the first two minutes, then the core stage burns on.", "El SLS Block 1 mide 322 pies de alto y pesa 5,75 millones de libras con combustible. Sus dos propulsores dan más del 75 por ciento del empuje en los primeros dos minutos, y luego sigue la etapa central."), ("booster",)),
         (x("The upper stage", "La etapa superior"), x("ESA says the upper stage of Ariane 6 carries about 30 tonnes of propellant and can restart up to four times, which lets it place satellites in different orbits.", "La ESA dice que la etapa superior del Ariane 6 lleva unas 30 toneladas de propelente y puede reencenderse hasta cuatro veces, lo que le permite poner satélites en distintas órbitas."), ("upper-stage",)),
         (x("The fairing", "La cofia"), x("The fairing is the nose shell that protects the payload on the way up. On Ariane 6 it is two half shells of carbon glass fibre composite, 5.4 metres wide, in 14 or 20 metre heights.", "La cofia es la cubierta de la punta que protege la carga durante el ascenso. En el Ariane 6 son dos medias conchas de material compuesto de fibra de carbono y vidrio, de 5,4 metros de ancho y 14 o 20 metros de alto."), ("fairing",)),
     ),
     "quiz": (
         (x("Why do rockets drop stages?", "¿Por qué sueltan etapas los cohetes?"), (x("To stop carrying empty tanks and engines", "Para dejar de cargar tanques y motores vacíos"), x("To make the rocket louder as it climbs", "Para hacer más ruido el cohete al subir"), x("To cool the engine with the falling parts", "Para enfriar el motor con las piezas que caen")), 0, x("Letting go of used parts means the rest is lighter and climbs higher.", "Soltar las partes usadas hace que el resto pese menos y suba más alto.")),
         (x("What does a fairing protect?", "¿Qué protege una cofia?"), (x("The launch pad from the blast", "La plataforma de lanzamiento del estallido"), x("The payload on the way up", "La carga durante el ascenso"), x("The engines from the flames", "Los motores de las llamas")), 1, x("The fairing shields the payload during the climb.", "La cofia protege la carga durante el ascenso.")),
         (x("Which stage can restart several times on Ariane 6?", "¿Qué etapa del Ariane 6 puede reencenderse varias veces?"), (x("The upper stage", "La etapa superior"), x("The side boosters", "Los propulsores laterales"), x("The fairing", "La cofia")), 0, x("ESA says the upper stage can restart up to four times.", "La ESA dice que la etapa superior puede reencenderse hasta cuatro veces.")),
     ),
     "sources": (STAGE, CRS6, SLS, ARI6), "also": ("staging", "meco")},
    {"slug": "rocket-steering", "title": x("Steering: tilting the engines", "Dirección: inclinar los motores"),
     "intro": x("A rocket has no wheel. It steers by pointing its push, with engines that tilt and a computer that decides when.", "Un cohete no tiene volante. Se dirige apuntando su empuje, con motores que se inclinan y una computadora que decide cuándo."),
     "steps": (
         (x("Point the push", "Apuntar el empuje"), x("The push of the engine goes along the nozzle. Tilt the nozzle a little and the push tilts too, which turns the rocket. This is called thrust vector control.", "El empuje del motor va a lo largo de la tobera. Si inclinas un poco la tobera, el empuje también se inclina y el cohete gira. Esto se llama control del vector de empuje."), ()),
         (x("Engines on a gimbal", "Motores sobre un cardán"), x("On the SLS core stage each of the four RS 25 engines sits on a gimbal bearing and is moved by two actuators, one for pitch and one for yaw.", "En la etapa central del SLS cada uno de los cuatro motores RS 25 va sobre un cojinete de cardán y lo mueven dos actuadores, uno para cabeceo y otro para guiñada."), ()),
         (x("Muscle and commands", "Fuerza y órdenes"), x("The eight actuators take commands from the flight software, and hydraulic systems at about 3,000 psi supply the power to push the engines.", "Los ocho actuadores reciben órdenes del software de vuelo, y sistemas hidráulicos de unas 3.000 psi aportan la fuerza para mover los motores."), ()),
         (x("Falcon 9 steers the same way", "El Falcon 9 se dirige igual"), x("Each Merlin engine tilts too. In NASA's 2015 press kit, kerosene from the turbopump works as the hydraulic fluid that moves the engine's actuators.", "Cada motor Merlin también se inclina. En el dossier de prensa de la NASA de 2015, el queroseno de la turbobomba funciona como fluido hidráulico que mueve los actuadores del motor."), ()),
         (x("Boosters steer too", "Los propulsores también se dirigen"), x("Each SLS solid booster has its own thrust vector control system and a movable nozzle. A flight computer on the core stage, built by Boeing, controls the flight.", "Cada propulsor sólido del SLS tiene su propio sistema de control del vector de empuje y una tobera móvil. Una computadora de vuelo en la etapa central, construida por Boeing, controla el vuelo."), ()),
     ),
     "quiz": (
         (x("How does a rocket steer?", "¿Cómo se dirige un cohete?"), (x("By tilting its engines", "Inclinando sus motores"), x("With a rudder in the air", "Con un timón en el aire"), x("By spinning the fairing", "Girando la cofia")), 0, x("Tilting the nozzle tilts the push, and that turns the rocket.", "Inclinar la tobera inclina el empuje, y eso gira el cohete.")),
         (x("What moves the SLS engines?", "¿Qué mueve los motores del SLS?"), (x("Actuators with hydraulic power", "Actuadores con fuerza hidráulica"), x("A pilot moving a lever by hand", "Un piloto moviendo una palanca a mano"), x("Wind pushing on the rocket's sides", "El viento empujando los lados del cohete")), 0, x("Eight actuators, powered by hydraulics, tilt the four engines on command.", "Ocho actuadores, con fuerza hidráulica, inclinan los cuatro motores por orden del software.")),
         (x("What decides when to tilt?", "¿Qué decide cuándo inclinar?"), (x("The flight computer", "La computadora de vuelo"), x("The launch pad", "La plataforma de lanzamiento"), x("The fairing", "La cofia")), 0, x("The flight software sends commands to the actuators.", "El software de vuelo envía órdenes a los actuadores.")),
     ),
     "sources": (TVC, CRS6, BOOST, SLS), "also": ()},
    {"slug": "rocket-building", "title": x("Building and testing a rocket", "Construir y probar un cohete"),
     "intro": x("Before a big rocket flies it is welded, shipped, fired while bolted down and rolled to the pad. Here is the path of NASA's Space Launch System.", "Antes de volar, un cohete grande se suelda, se transporta, se enciende atornillado al suelo y se lleva a la plataforma. Este es el camino del Space Launch System de la NASA."),
     "steps": (
         (x("Welding the tanks", "Soldar los tanques"), x("At Michoud, Louisiana, the SLS core stage tanks are welded in the Vertical Assembly Center, called the largest spacecraft welding tool in the world. The hydrogen tank holds 537,000 gallons and the oxygen tank 196,000.", "En Michoud, Luisiana, los tanques de la etapa central del SLS se sueldan en el Vertical Assembly Center, llamado la mayor herramienta de soldadura de naves del mundo. El tanque de hidrógeno lleva 537.000 galones y el de oxígeno 196.000."), ()),
         (x("Casting the boosters", "Vaciar los propulsores"), x("The booster segments are cast with propellant in Utah, checked with X rays and ultrasound, then shipped by train to Kennedy Space Center to be stacked.", "Los segmentos de los propulsores se llenan con propelente en Utah, se revisan con rayos X y ultrasonido, y se envían en tren al Centro Espacial Kennedy para apilarse."), ("booster",)),
         (x("The static fire", "La prueba de encendido"), x("The core stage went by barge to Stennis Space Center for the Green Run, eight tests ending in a hot fire. On March 18, 2021 its four engines ran about 8 minutes 19 seconds with over 1.6 million pounds of thrust.", "La etapa central fue en barcaza al Centro Espacial Stennis para la Green Run, ocho pruebas que terminan en un encendido. El 18 de marzo de 2021 sus cuatro motores funcionaron unos 8 minutos 19 segundos con más de 1,6 millones de libras de empuje."), ()),
         (x("Rollout to the pad", "Traslado a la plataforma"), x("On January 17, 2026 crawler transporter 2 carried the Artemis II rocket about 4 miles to Pad 39B at a top speed of 0.82 miles per hour. The trip took nearly 12 hours.", "El 17 de enero de 2026 el transportador de oruga 2 llevó el cohete de Artemis II unas 4 millas hasta la plataforma 39B a una velocidad máxima de 0,82 millas por hora. El viaje duró casi 12 horas."), ()),
         (x("The wet dress rehearsal", "El ensayo general con combustible"), x("At the pad the team loads super cold propellant, runs the countdown and practices draining the rocket. NASA's first Artemis II try on February 2, 2026 stopped at T minus 5 minutes 15 seconds after a hydrogen leak.", "En la plataforma el equipo carga propelente muy frío, hace la cuenta regresiva y practica el vaciado del cohete. El primer intento de Artemis II de la NASA, el 2 de febrero de 2026, se detuvo a T menos 5 minutos 15 segundos por una fuga de hidrógeno."), ("t-minus", "hold")),
     ),
     "quiz": (
         (x("What is a static fire?", "¿Qué es una prueba de encendido estático?"), (x("Firing the engines while the rocket is held down", "Encender los motores con el cohete sujeto"), x("A fireworks show held for the build crew", "Un espectáculo de fuegos artificiales para el equipo de construcción"), x("The first flight with a crew on board", "El primer vuelo con tripulación a bordo")), 0, x("The engines run at full power while the stage stays bolted to a test stand.", "Los motores funcionan a plena potencia mientras la etapa queda atornillada a un banco de pruebas.")),
         (x("How did the Artemis II rocket get to the pad?", "¿Cómo llegó el cohete de Artemis II a la plataforma?"), (x("On a crawler transporter at under one mile an hour", "En un transportador de oruga a menos de una milla por hora"), x("By a fleet of helicopters lifting it whole", "Con una flota de helicópteros que lo levanta entero"), x("It flew there under its own engines", "Voló hasta allí con sus propios motores")), 0, x("The crawler's top speed was 0.82 miles per hour.", "La velocidad máxima del transportador fue de 0,82 millas por hora.")),
         (x("What is a wet dress rehearsal for?", "¿Para qué sirve un ensayo general con combustible?"), (x("Practicing the countdown with real propellant", "Practicar la cuenta regresiva con propelente real"), x("Washing the rocket with water after flight", "Lavar el cohete con agua después del vuelo"), x("Testing the fairing in a wind tunnel", "Probar la cofia en un túnel de viento")), 0, x("The team loads propellant and runs the countdown without launching.", "El equipo carga propelente y hace la cuenta regresiva sin lanzar.")),
     ),
     "sources": (PIECE, BOOST, GREEN, HOT, ROLL, WDR), "also": ()},
)

ES["Thrust, engines, fuels, stages, steering, and how a rocket is built and tested."] = "Empuje, motores, combustibles, etapas, dirección y cómo se construye y se prueba un cohete."
UI_ES = {"How rockets work and are built": "Cómo funcionan y se construyen los cohetes"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "How rockets work and are built lessons (academy_howrockets.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-howrockets.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
