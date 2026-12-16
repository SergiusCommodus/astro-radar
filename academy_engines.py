"""Astro Academy, topic: Rocket engines in plain words (/academy/<slug>/, Spanish from es_site.py). Five lessons of 4 to 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA page named under Sources and read on 16 December 2026 (docs/research_engines.json). Gaps, left out on purpose:
no JAXA, ESA or provider page about engines was read (SpaceX, Blue Origin and Rocket Lab pages are not readable by our reader), so no Merlin, Raptor, BE 4 or Rutherford numbers;
the ion engine's grids and neutralizer (only a search summary of a NASA page, whose page answered 404); no specific impulse figure; the RS 25 mass differs between NASA sheets
(7,750 and 7,800 pounds), so the weight is left out; no gram or dollar costs. Our own words; no hyphens in copy.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_engines.py --es`)."""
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
SOLID = src("NASA Glenn: Solid rocket engine", "NASA Glenn: motor cohete de combustible sólido", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/solid-rocket-engine/")
LIQ = src("NASA Glenn: Liquid rocket engine", "NASA Glenn: motor cohete de combustible líquido", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/liquid-rocket-engine/")
PARTS = src("NASA Glenn: Rocket parts", "NASA Glenn: partes de un cohete", "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/rocket-parts/")
SRB = src("NASA: SLS solid rocket booster fact sheet (July 2024)", "NASA: hoja técnica del propulsor sólido del SLS (julio de 2024)", "https://www.nasa.gov/wp-content/uploads/2024/07/sls-4904-sls-solid-rocket-booster-fact-sheet-jul2024-508.pdf")
RSFS = src("NASA: SLS RS 25 core stage engine fact sheet", "NASA: hoja técnica del motor RS 25 de la etapa central del SLS", "https://www.nasa.gov/sites/default/files/atoms/files/sls_rs25_engine_fs_508.pdf")
RSLIN = src("NASA: The RS 25 engine, lineage of the Space Launch System powerhouse", "NASA: el motor RS 25, el linaje del motor del Space Launch System", "https://www.nasa.gov/image-article/rs-25-engine-lineage-of-space-launch-system-powerhouse")
CORE = src("NASA: SLS core stage", "NASA: etapa central del SLS", "https://www.nasa.gov/reference/sls-space-launch-system-core-stage/")
ION = src("NASA Science: Ion propulsion (Dawn)", "NASA Science: propulsión iónica (Dawn)", "https://science.nasa.gov/mission/dawn/technology/ion-propulsion/")

DIAGRAMS = {
    "eng-solid": ('<rect x="110" y="70" width="140" height="230" rx="20" ' + S + '/><g data-from="1"><rect x="165" y="90" width="30" height="190" rx="6" class="arc" ' + S + '/></g>'
                  '<g data-from="2"><path d="M150 100 L170 100 M190 100 L210 100 M150 150 H170 M190 150 H210" class="arc" ' + S + '/></g><g data-from="3"><path d="M130 300 L150 330 H210 L230 300" ' + S + '/></g>'
                  '<g data-from="4"><circle cx="180" cy="360" r="9" class="dot"/><circle cx="160" cy="372" r="6" class="dot"/><circle cx="200" cy="372" r="6" class="dot"/></g>'
                  '<g data-from="5"><path d="M60 90 H100 M60 130 H100 M60 170 H100 M60 210 H100 M60 250 H100" ' + S + '/></g>'),
    "eng-liquid": ('<g data-from="1"><rect x="40" y="50" width="70" height="110" rx="12" ' + S + '/><rect x="250" y="50" width="70" height="110" rx="12" class="arc" ' + S + '/></g>'
                   '<g data-from="2"><path d="M110 120 H150 M250 120 H210" ' + S + '/><circle cx="130" cy="120" r="8" class="dot"/><circle cx="230" cy="120" r="8" class="dot"/></g>'
                   '<g data-from="3"><rect x="150" y="90" width="60" height="70" rx="8" ' + S + '/></g><g data-from="4"><path d="M160 160 L172 200 H188 L200 160" class="arc" ' + S + '/><path d="M150 260 L172 200 H188 L210 260" ' + S + '/></g>'
                   '<g data-from="5"><path d="M180 270 V320 M170 310 L180 322 L190 310" class="arc" ' + S + '/></g><g data-from="6"><circle cx="90" cy="300" r="18" ' + S + '/><circle cx="270" cy="300" r="18" ' + S + '/><path d="M72 300 H108 M252 300 H288" class="arc" ' + S + '/></g>'),
    "eng-steer": ('<rect x="150" y="50" width="60" height="190" rx="14" ' + S + '/><g data-from="1"><path d="M150 100 H210 M150 160 H210" class="arc" ' + S + '/></g>'
                  '<g data-from="2"><path d="M165 240 L150 290 M195 240 L210 290" ' + S + '/><path d="M170 255 L185 285 M190 255 L175 285" class="arc" ' + S + '/></g>'
                  '<g data-from="3"><path d="M165 240 L172 300 H188 L195 240" class="arc" ' + S + '/><path d="M120 300 A70 70 0 0 0 240 300" class="arc dash" ' + S + '/></g>'
                  '<g data-from="4"><rect x="60" y="320" width="240" height="22" rx="4" ' + S + '/></g>'),
    "eng-rs25": ('<g data-from="1"><circle cx="180" cy="70" r="30" ' + S + '/><path d="M165 70 H195" class="arc" ' + S + '/></g><g data-from="2"><circle cx="110" cy="190" r="14" ' + S + '/><circle cx="150" cy="190" r="14" ' + S + '/><circle cx="210" cy="190" r="14" ' + S + '/><circle cx="250" cy="190" r="14" ' + S + '/></g>'
                 '<g data-from="3"><path d="M110 215 L120 250 H140 L150 215 M210 215 L220 250 H240 L250 215" class="arc" ' + S + '/></g>'
                 '<g data-from="4"><path d="M60 300 H300" ' + S + '/><circle cx="60" cy="300" r="6" class="dot"/><circle cx="300" cy="300" r="6" class="dot"/></g>'
                 '<g data-from="5"><path d="M60 340 H300" ' + S + '/><path d="M60 340 H260" class="arc" ' + S + '/></g><g data-from="6"><rect x="120" y="360" width="120" height="14" rx="4" class="arc" ' + S + '/></g>'),
    "eng-ion": ('<g data-from="1"><circle cx="90" cy="120" r="10" class="dot"/><circle cx="130" cy="120" r="10" class="dot"/><circle cx="170" cy="120" r="10" class="dot"/><circle cx="210" cy="120" r="10" class="dot"/><circle cx="250" cy="120" r="10" class="dot"/></g>'
                '<g data-from="2"><circle cx="180" cy="220" r="26" ' + S + '/><path d="M168 220 H192" class="arc" ' + S + '/></g><g data-from="3"><rect x="140" y="290" width="80" height="2" ' + S + '/><path d="M180 296 V308" class="arc" ' + S + '/></g>'
                '<g data-from="4"><path d="M170 330 H190" class="arc" ' + S + '/><circle cx="180" cy="352" r="5" class="dot"/></g><g data-from="5"><path d="M60 380 H300 M280 366 l16 14 l-16 14" ' + S + '/></g><g data-from="6"><path d="M60 400 H120" ' + S + '/><path d="M60 420 H300" class="arc dash" ' + S + '/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("eng-solid", x("Solid engines: one block that burns", "Motores sólidos: un bloque que arde"),
       x("A solid rocket engine is a block of propellant with a hole down the middle. Light it and it burns until it is gone.", "Un motor cohete sólido es un bloque de propergol con un hueco en el centro. Lo enciendes y arde hasta acabarse."),
       ((x("A block with a hole", "Un bloque con un hueco"), x("NASA Glenn says a solid rocket mixes the fuel and the oxidizer into one solid propellant, packed into a cylinder. A hole through the cylinder is the combustion chamber.", "NASA Glenn dice que un cohete sólido mezcla el combustible y el oxidante en un solo propergol sólido, empacado en un cilindro. Un hueco a lo largo del cilindro es la cámara de combustión."), ()),
        (x("It burns from the surface", "Arde desde la superficie"), x("The burning happens on the surface of the propellant, and a flame front moves into the block. The hot gas is pushed out through a nozzle. Designers use different hole shapes to control how the thrust changes.", "La combustión ocurre en la superficie del propergol, y un frente de llama avanza hacia dentro del bloque. El gas caliente sale por una tobera. Los diseñadores usan huecos de distintas formas para controlar cómo cambia el empuje."), ()),
        (x("Fine in space", "Funciona en el espacio"), x("The oxidizer is mixed into the propellant, so solid rockets can make thrust in a vacuum. Propellers and gas turbines cannot, because they need air.", "El oxidante va mezclado en el propergol, así que los cohetes sólidos pueden dar empuje en el vacío. Las hélices y las turbinas de gas no pueden, porque necesitan aire."), ()),
        (x("Where they are used", "Dónde se usan"), x("NASA Glenn lists missiles, model rockets and boosters for satellite launchers. The Space Shuttle, Delta II and Titan III all used solid boosters strapped to their sides.", "NASA Glenn menciona misiles, cohetes a escala y propulsores para lanzadores de satélites. El transbordador espacial, el Delta II y el Titan III usaban propulsores sólidos atados a sus costados."), ()),
        (x("The biggest one", "El más grande"), x("NASA calls the SLS booster the largest, most powerful solid booster to ever fly. Each one is 177 feet long and 12 feet across, weighs 1.6 million pounds and makes 3.6 million pounds of thrust for 126 seconds. It burns about six tons of propellant every second.", "La NASA llama al propulsor del SLS el propulsor sólido más grande y potente que ha volado. Cada uno mide 177 pies de largo y 12 de ancho, pesa 1.6 millones de libras y da 3.6 millones de libras de empuje durante 126 segundos. Quema unas seis toneladas de propergol por segundo."), ()),
        (x("Built in five pieces", "Armado en cinco piezas"), x("The SLS booster has five propellant segments, one more than the four of the shuttle booster. Northrop Grumman makes them in Utah and they travel by train to Kennedy Space Center in Florida. The steel cases were used on earlier shuttle flights.", "El propulsor del SLS tiene cinco segmentos de propergol, uno más que los cuatro del propulsor del transbordador. Northrop Grumman los fabrica en Utah y viajan en tren al Centro Espacial Kennedy en Florida. Las cubiertas de acero se usaron en vuelos anteriores del transbordador."), ())),
       ((x("What is the hole through the middle of a solid propellant block?", "¿Qué es el hueco a lo largo del bloque de propergol sólido?"), (x("The combustion chamber", "La cámara de combustión"), x("The fuel tank that feeds the engine", "El tanque de combustible que alimenta el motor"), x("The nozzle where the gas leaves", "La tobera por donde sale el gas")), 0, x("Step 1 says the hole is the combustion chamber.", "El paso 1 dice que el hueco es la cámara de combustión.")),
        (x("Why can a solid rocket make thrust in space?", "¿Por qué un cohete sólido puede dar empuje en el espacio?"), (x("The oxidizer is mixed into the propellant", "El oxidante va mezclado en el propergol"), x("It pulls in air", "Toma aire"), x("It uses sunlight", "Usa la luz del Sol")), 0, x("Step 3 gives the reason.", "El paso 3 da la razón.")),
        (x("How many propellant segments does the SLS booster have?", "¿Cuántos segmentos de propergol tiene el propulsor del SLS?"), (x("Five", "Cinco"), x("Two", "Dos"), x("Nine", "Nueve")), 0, x("Step 6 says five, one more than the shuttle booster.", "El paso 6 dice cinco, uno más que el propulsor del transbordador."))),
       (SOLID, PARTS, SRB)),
    _l("eng-liquid", x("Liquid engines: tanks, pumps and a chamber", "Motores líquidos: tanques, bombas y una cámara"),
       x("A liquid engine keeps fuel and oxidizer apart until the moment they burn.", "Un motor líquido mantiene separados el combustible y el oxidante hasta el momento de quemarlos."),
       ((x("Two tanks, one chamber", "Dos tanques, una cámara"), x("In a liquid rocket the fuel and the oxidizer are stored apart. They are pumped into a combustion chamber, where they mix and burn.", "En un cohete líquido el combustible y el oxidante se guardan por separado. Se bombean a una cámara de combustión, donde se mezclan y arden."), ()),
        (x("The parts", "Las partes"), x("NASA Glenn describes the V2, an early liquid rocket, as having fuel and oxidizer tanks, pumps, a combustion chamber with a nozzle, and the plumbing that joins them.", "NASA Glenn describe al V2, un cohete líquido temprano, con tanques de combustible y oxidante, bombas, una cámara de combustión con tobera y las tuberías que los unen."), ()),
        (x("The throat", "La garganta"), x("The nozzle throat is its smallest cross section. Hot gas at high pressure squeezes through it, and the flow there reaches Mach 1.0 before the nozzle speeds it up further.", "La garganta de la tobera es su sección más pequeña. El gas caliente a alta presión pasa por ahí, y el flujo llega a Mach 1.0 antes de que la tobera lo acelere más."), ()),
        (x("Shape sets the speed", "La forma fija la velocidad"), x("The ratio of the exit area to the throat area sets how fast the exhaust leaves and at what pressure. Thrust depends on the flow rate, the exit speed and the exit pressure, all of which come from the nozzle design.", "La proporción entre el área de salida y el área de la garganta fija qué tan rápido sale el escape y con qué presión. El empuje depende del flujo, la velocidad de salida y la presión de salida, que vienen del diseño de la tobera."), ()),
        (x("Air not needed", "No necesita aire"), x("Rockets can make thrust in a vacuum because they carry their oxidizer on board. Gas turbines and propellers need the air around them, so they cannot work in space.", "Los cohetes pueden dar empuje en el vacío porque llevan su oxidante a bordo. Las turbinas de gas y las hélices necesitan el aire que las rodea, así que no pueden funcionar en el espacio."), ()),
        (x("What they have flown", "Qué han llevado al espacio"), x("NASA Glenn lists the Space Shuttle, which carried people to orbit, many unmanned rockets that place satellites in orbit, and several high speed research aircraft after World War II.", "NASA Glenn menciona al transbordador espacial, que llevó personas a la órbita, muchos cohetes sin tripulación que ponen satélites en órbita y varios aviones de investigación de alta velocidad después de la Segunda Guerra Mundial."), ())),
       ((x("Where do the fuel and the oxidizer meet in a liquid engine?", "¿Dónde se encuentran el combustible y el oxidante en un motor líquido?"), (x("In the combustion chamber", "En la cámara de combustión"), x("In the fuel tank", "En el tanque de combustible"), x("In the nozzle exit", "En la salida de la tobera")), 0, x("Step 1 says they are pumped into the chamber.", "El paso 1 dice que se bombean a la cámara.")),
        (x("What is the throat of a nozzle?", "¿Qué es la garganta de una tobera?"), (x("Its smallest cross section", "Su sección más pequeña"), x("Its widest part, at the bottom", "Su parte más ancha, en la base"), x("Its outer skin, made of metal", "Su piel exterior, hecha de metal")), 0, x("Step 3 gives the definition.", "El paso 3 da la definición.")),
        (x("Why can a rocket work where there is no air?", "¿Por qué un cohete puede funcionar donde no hay aire?"), (x("It carries its oxidizer on board", "Lleva su oxidante a bordo"), x("It uses the Moon's gravity to push itself", "Usa la gravedad de la Luna para impulsarse"), x("It burns the dust it finds in space", "Quema el polvo que encuentra en el espacio")), 0, x("Step 5 gives the reason.", "El paso 5 da la razón."))),
       (LIQ, PARTS)),
    _l("eng-steer", x("Steering by pointing the thrust", "Dirigir apuntando el empuje"),
       x("A rocket has no wheel. It turns by changing the direction its engine pushes.", "Un cohete no tiene volante. Gira cambiando la dirección en que empuja su motor."),
       ((x("Four systems", "Cuatro sistemas"), x("NASA Glenn says a full size rocket has four major systems: structural, payload, guidance and propulsion. Propulsion makes up most of the rocket.", "NASA Glenn dice que un cohete de tamaño real tiene cuatro sistemas principales: estructura, carga útil, guía y propulsión. La propulsión es la mayor parte del cohete."), ()),
        (x("Guidance", "La guía"), x("Guidance can include sensors, onboard computers, radars and communication equipment. It decides which way the thrust should point.", "La guía puede incluir sensores, computadoras a bordo, radares y equipo de comunicación. Decide hacia dónde debe apuntar el empuje."), ()),
        (x("Old and new", "Antes y ahora"), x("The V2 used small vanes in the exhaust of its nozzle to deflect the thrust. NASA says modern rockets typically rotate the nozzle to steer.", "El V2 usaba pequeñas aletas en el escape de su tobera para desviar el empuje. La NASA dice que los cohetes modernos suelen girar la tobera para dirigirse."), ()),
        (x("A booster steers too", "Un propulsor también se dirige"), x("On the SLS booster, avionics in the forward skirt monitor the booster and steer its nozzle. The aft skirt holds the thrust vector control system, which steers the nozzle on commands from those avionics.", "En el propulsor del SLS, la aviónica de la falda delantera vigila el propulsor y dirige su tobera. La falda trasera tiene el sistema de control del vector de empuje, que dirige la tobera con órdenes de esa aviónica."), ())),
       ((x("Which system makes up most of a rocket?", "¿Qué sistema es la mayor parte de un cohete?"), (x("Propulsion", "La propulsión"), x("Payload", "La carga útil"), x("Fins", "Las aletas")), 0, x("Step 1 says propulsion is most of the rocket.", "El paso 1 dice que la propulsión es la mayor parte del cohete.")),
        (x("How did the V2 deflect its thrust?", "¿Cómo desviaba su empuje el V2?"), (x("Small vanes in the exhaust", "Con pequeñas aletas en el escape"), x("Wheels on the ground", "Con ruedas en el suelo"), x("Parachutes", "Con paracaídas")), 0, x("Step 3 says vanes in the exhaust.", "El paso 3 dice aletas en el escape.")),
        (x("What steers the nozzle of the SLS booster?", "¿Qué dirige la tobera del propulsor del SLS?"), (x("The thrust vector control system in the aft skirt", "El sistema de control del vector de empuje en la falda trasera"), x("A pilot", "Un piloto"), x("The wind", "El viento")), 0, x("Step 4 names the aft skirt system.", "El paso 4 nombra el sistema de la falda trasera."))),
       (PARTS, SRB)),
    _l("eng-rs25", x("The RS 25: one engine, many flights", "El RS 25: un motor, muchos vuelos"),
       x("The engine that flew on the space shuttle now flies again on the Space Launch System.", "El motor que voló en el transbordador espacial vuelve a volar en el Space Launch System."),
       ((x("A shuttle workhorse", "El caballo de batalla del transbordador"), x("The RS 25 powered the space shuttle for over three decades and completed 135 missions, NASA says. It was first known as the Space Shuttle Main Engine.", "El RS 25 impulsó al transbordador espacial por más de tres décadas y completó 135 misiones, dice la NASA. Primero se conoció como el Motor Principal del Transbordador Espacial."), ()),
        (x("Tested again and again", "Probado una y otra vez"), x("NASA calls it one of the most tested large rocket engines in history, with more than 3,000 starts and more than 1 million seconds of ground test and flight firing.", "La NASA lo llama uno de los motores grandes más probados de la historia, con más de 3,000 encendidos y más de 1 millón de segundos de pruebas en tierra y disparos en vuelo."), ()),
        (x("Four on SLS", "Cuatro en el SLS"), x("Every SLS configuration uses the core stage with four RS 25 engines. They burn liquid hydrogen and liquid oxygen for about 8 minutes.", "Cada configuración del SLS usa la etapa central con cuatro motores RS 25. Queman hidrógeno líquido y oxígeno líquido por unos 8 minutos."), ()),
        (x("Vacuum thrust", "Empuje en el vacío"), x("Vacuum thrust is the push an engine makes where there is no air. At full throttle each RS 25 makes 512,300 pounds of it, and 416,300 pounds at sea level. Each engine is about 14 feet tall and 8 feet wide.", "El empuje en el vacío es la fuerza que da un motor donde no hay aire. A toda potencia cada RS 25 da 512,300 libras, y 416,300 libras al nivel del mar. Cada motor mide unos 14 pies de alto y 8 de ancho."), ()),
        (x("Very hot and very cold", "Muy caliente y muy frío"), x("NASA lists the engine's working temperatures from minus 423 to plus 6,000 degrees Fahrenheit.", "La NASA indica que las temperaturas de trabajo del motor van de menos 423 a más 6,000 grados Fahrenheit."), ()),
        (x("Turned up for SLS", "Más potencia para el SLS"), x("On the shuttle the engines routinely ran at 104.5 percent of their original rated thrust. For SLS, tests certified them to run at 109 percent. Each got a new controller and extra insulation for the hotter launch next to the boosters.", "En el transbordador los motores funcionaban de rutina al 104.5 por ciento de su empuje nominal original. Para el SLS, las pruebas los certificaron para funcionar al 109 por ciento. Cada uno recibió un controlador nuevo y aislamiento extra para el lanzamiento más caliente junto a los propulsores."), ())),
       ((x("How many missions did the RS 25 complete on the shuttle?", "¿Cuántas misiones completó el RS 25 en el transbordador?"), (x("135", "135"), x("35", "35"), x("1,350", "1,350")), 0, x("Step 1 says 135 missions.", "El paso 1 dice 135 misiones.")),
        (x("What does the RS 25 burn?", "¿Qué quema el RS 25?"), (x("Liquid hydrogen and liquid oxygen", "Hidrógeno líquido y oxígeno líquido"), x("Solid propellant packed in a block", "Propelente sólido compactado en un bloque"), x("Xenon gas, like an ion engine uses", "Gas xenón, como el que usa un motor iónico")), 0, x("Step 3 names the two propellants.", "El paso 3 nombra los dos propergoles.")),
        (x("Why did each engine get extra insulation for SLS?", "¿Por qué cada motor recibió aislamiento extra para el SLS?"), (x("The launch is hotter next to the boosters", "El lanzamiento es más caliente junto a los propulsores"), x("To make the engine lighter", "Para hacer el motor más ligero"), x("To keep the fuel frozen", "Para mantener el combustible congelado")), 0, x("Step 6 gives the reason.", "El paso 6 da la razón."))),
       (RSFS, RSLIN, CORE)),
    _l("eng-ion", x("Ion engines: a tiny push that lasts", "Motores iónicos: un empuje diminuto que dura"),
       x("An ion engine pushes very gently, but for a very long time. NASA's Dawn mission shows how.", "Un motor iónico empuja con mucha suavidad, pero durante muchísimo tiempo. La misión Dawn de la NASA lo muestra."),
       ((x("Pushing with electricity", "Empujar con electricidad"), x("An ion engine uses an electrical charge to accelerate ions from xenon fuel. NASA says the ions leave at a speed 7 to 10 times that of chemical engines.", "Un motor iónico usa una carga eléctrica para acelerar iones de combustible de xenón. La NASA dice que los iones salen a una velocidad de 7 a 10 veces la de los motores químicos."), ()),
        (x("Why xenon", "Por qué xenón"), x("Xenon is the fuel in the ion engines of NASA's Dawn spacecraft. NASA chose it because it is chemically inert, easy to store in a compact form, and its atoms are heavy, which gives a relatively large thrust.", "El xenón es el combustible de los motores iónicos de la nave Dawn de la NASA. La NASA lo eligió porque es químicamente inerte, fácil de guardar de forma compacta y sus átomos son pesados, lo que da un empuje relativamente grande."), ()),
        (x("A very gentle push", "Un empuje muy suave"), x("At maximum thrust each Dawn engine makes 91 millinewtons, about the force of holding one sheet of notebook paper in your hand. At full throttle it would take four days to go from 0 to 60 miles per hour.", "Al máximo empuje cada motor de Dawn da 91 milinewtons, más o menos la fuerza de sostener una hoja de cuaderno en la mano. A toda potencia tardaría cuatro días en ir de 0 a 60 millas por hora."), ()),
        (x("Sipping fuel", "Sorbos de combustible"), x("At maximum thrust an engine uses about 3.25 milligrams of xenon per second. Dawn carried 425 kilograms (937 pounds) of xenon at launch.", "Al máximo empuje un motor gasta unos 3.25 miligramos de xenón por segundo. Dawn llevó 425 kilogramos (937 libras) de xenón al lanzamiento."), ()),
        (x("Running for years", "Funcionar por años"), x("Before launch NASA planned 979 days of thrusting to reach Dawn's first science orbit, and over 2,000 days across the mission. The record before Dawn was Deep Space 1, with 678 days of ion propulsion.", "Antes del lanzamiento la NASA planeó 979 días de empuje para llegar a la primera órbita científica de Dawn, y más de 2,000 días en toda la misión. El récord antes de Dawn era el de Deep Space 1, con 678 días de propulsión iónica."), ()),
        (x("Slow but it adds up", "Lento pero se acumula"), x("NASA says the total change in speed from Dawn's ion engines is comparable to the push of the Delta II rocket. The Delta II delivers its push in minutes, while the ion system works for thousands of days.", "La NASA dice que el cambio total de velocidad de los motores iónicos de Dawn es comparable al empuje del cohete Delta II. El Delta II da su empuje en minutos, mientras que el sistema iónico trabaja miles de días."), ())),
       ((x("What fuel does Dawn's ion engine use?", "¿Qué combustible usa el motor iónico de Dawn?"), (x("Xenon", "Xenón"), x("Kerosene", "Queroseno"), x("Solid propellant", "Propergol sólido")), 0, x("Step 2 names xenon.", "El paso 2 nombra el xenón.")),
        (x("How strong is the push of one Dawn engine at maximum thrust?", "¿Qué tan fuerte es el empuje de un motor de Dawn al máximo?"), (x("About the weight of one sheet of paper", "Más o menos el peso de una hoja de papel"), x("About the weight of a car", "Más o menos el peso de un auto"), x("About the weight of a rocket", "Más o menos el peso de un cohete")), 0, x("Step 3 compares it to a sheet of notebook paper.", "El paso 3 lo compara con una hoja de cuaderno.")),
        (x("How can such a small push still matter?", "¿Cómo puede importar un empuje tan pequeño?"), (x("It keeps working for thousands of days", "Sigue trabajando miles de días"), x("It is stronger than a rocket engine at liftoff", "Es más fuerte que un motor de cohete en el despegue"), x("It only needs to fire for about one minute", "Solo necesita encenderse por cerca de un minuto")), 0, x("Step 6 says it adds up over thousands of days.", "El paso 6 dice que se acumula en miles de días."))),
       (ION,)),
)

# (term, lesson slug, step index from 0, Spanish name): each is defined in its own words by that step
GLOSSARY = (
    ("Nozzle throat", "eng-liquid", 2, "Garganta de la tobera"),
    ("Thrust vector control", "eng-steer", 3, "Control del vector de empuje"),
    ("Vacuum thrust", "eng-rs25", 3, "Empuje en el vacío"),
    ("Ion engine", "eng-ion", 0, "Motor iónico"),
    ("Xenon", "eng-ion", 1, "Xenón"),
)

ES["Rocket engines in plain words"] = "Motores de cohete en palabras sencillas"
ES["How solid, liquid and ion engines work, how a rocket steers and the RS 25 that flew on the shuttle and flies on SLS, in NASA's words."] = "Cómo funcionan los motores sólidos, líquidos e iónicos, cómo se dirige un cohete y el RS 25 que voló en el transbordador y vuela en el SLS, con palabras de la NASA."
UI_ES = {"Rocket engines in plain words": "Motores de cohete en palabras sencillas"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Rocket engines in plain words lessons (academy_engines.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-engines.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
