"""Astro Academy, topic: Satellites that watch the Earth (/academy/<slug>/, Spanish from es_site.py). Six lessons of 5 or 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA, NOAA or USGS page named under Sources and read on 16 December 2026 (docs/research_eyes.json). Gaps, left out on purpose:
what sun synchronous means in words (no official page read defines it; the lesson gives only Landsat 9's own numbers: 98.2 degrees, 10:12 a.m. crossing), Landsat's swath
width and pixel footprint (USGS gives overlap and 30 m only), Sentinel 2's orbit and resolution (ESA's page gives neither), JPSS and GOES orbit heights in kilometers
(NOAA gives 22,236 miles only; the conversion is plain arithmetic), the distance of DSCOVR in kilometers (NOAA says about one million miles), NASA's Earthdata pages
on spatial resolution and remote sensing (403) and NOAA's orbit explainer (404). Our own words; no hyphens in copy.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_eyes.py --es`)."""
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
GEO = src("NOAA: Geostationary satellites", "NOAA: satélites geoestacionarios", "https://www.nesdis.noaa.gov/our-satellites/currently-flying/geostationary-satellites")
JPSS = src("NOAA: Joint Polar Satellite System", "NOAA: Sistema Satelital Polar Conjunto", "https://www.nesdis.noaa.gov/our-satellites/currently-flying/joint-polar-satellite-system")
JPSS2 = src("NOAA: Joint Polar Satellite System mission page", "NOAA: página de la misión del Sistema Satelital Polar Conjunto", "https://www.nesdis.noaa.gov/current-satellite-missions/currently-flying/joint-polar-satellite-system")
LS9 = src("USGS: Landsat 9", "USGS: Landsat 9", "https://www.usgs.gov/landsat-missions/landsat-9")
LSMIS = src("USGS: Landsat satellite missions", "USGS: misiones satelitales Landsat", "https://www.usgs.gov/landsat-missions/landsat-satellite-missions")
LSNASA = src("NASA: Landsat", "NASA: Landsat", "https://science.nasa.gov/mission/landsat")
EPIC = src("NASA: About EPIC", "NASA: acerca de EPIC", "https://epic.gsfc.nasa.gov/about/epic")
DSC = src("NOAA: DSCOVR, Deep Space Climate Observatory", "NOAA: DSCOVR, Observatorio del Clima del Espacio Profundo", "https://www.nesdis.noaa.gov/current-satellite-missions/currently-flying/dscovr-deep-space-climate-observatory")

DIAGRAMS = {
    "eye-orbits": ('<circle cx="180" cy="190" r="46" ' + S + '/><g data-from="1"><circle cx="180" cy="190" r="130" class="arc dash" ' + S + '/><rect x="298" y="176" width="26" height="26" rx="4" class="arc" ' + S + '/></g>'
                   '<g data-from="2"><path d="M298 180 L200 150 M298 196 L200 232" class="arc dash" ' + S + '/></g>'
                   '<g data-from="3"><ellipse cx="180" cy="190" rx="38" ry="64" class="arc" ' + S + '/><circle cx="180" cy="126" r="5" class="dot"/></g>'
                   '<g data-from="4"><path d="M40 330 H320" ' + S + '/><circle cx="90" cy="330" r="6" class="dot"/><path d="M200 330 h14 M228 330 h14 M256 330 h14" class="arc" ' + S + '/></g>'),
    "eye-sync": ('<circle cx="180" cy="200" r="52" ' + S + '/><g data-from="1"><ellipse cx="180" cy="200" rx="30" ry="86" class="arc" ' + S + '/></g>'
                 '<g data-from="2"><circle cx="180" cy="114" r="6" class="dot"/><path d="M180 100 V40" class="arc dash" ' + S + '/></g>'
                 '<g data-from="3"><circle cx="300" cy="64" r="22" ' + S + '/><path d="M300 28 V20 M300 108 V100 M264 64 H256 M344 64 H336" class="arc" ' + S + '/></g>'
                 '<g data-from="4"><path d="M120 200 C120 300 146 320 180 320" class="arc dash" ' + S + '/></g>'
                 '<g data-from="5"><path d="M60 300 H140 M60 316 H140 M110 308 H190" ' + S + '/><rect x="60" y="296" width="80" height="24" class="arc" ' + S + '/></g>'),
    "eye-weather": ('<circle cx="180" cy="220" r="60" ' + S + '/><g data-from="1"><rect x="160" y="40" width="40" height="22" rx="4" ' + S + '/><path d="M170 62 L150 150 M190 62 L210 150" class="arc dash" ' + S + '/></g>'
                    '<g data-from="2"><path d="M130 190 C110 170 150 150 170 170 C190 150 230 170 210 200 C190 210 150 210 130 190z" class="arc" ' + S + '/></g>'
                    '<g data-from="3"><path d="M180 200 L168 224 H186 L174 250" class="dot" ' + S + '/></g>'
                    '<g data-from="4"><ellipse cx="260" cy="220" rx="20" ry="60" class="arc" ' + S + '/><circle cx="260" cy="160" r="5" class="dot"/></g>'
                    '<g data-from="5"><circle cx="60" cy="70" r="18" ' + S + '/><path d="M60 40 V30 M60 100 V110 M30 70 H20 M90 70 H100" class="arc" ' + S + '/></g>'),
    "eye-land": ('<g data-from="1"><rect x="40" y="260" width="80" height="60" rx="6" ' + S + '/></g><g data-from="2"><rect x="140" y="230" width="80" height="90" rx="6" class="arc" ' + S + '/></g>'
                 '<g data-from="3"><rect x="240" y="200" width="80" height="120" rx="6" class="arc" ' + S + '/><path d="M250 220 H310 M250 240 H290" ' + S + '/></g>'
                 '<g data-from="4"><path d="M60 160 C120 130 200 190 300 110" class="arc dash" ' + S + '/><circle cx="300" cy="110" r="6" class="dot"/></g>'
                 '<g data-from="5"><circle cx="180" cy="60" r="26" ' + S + '/><path d="M168 60 H192 M180 48 V72" class="arc" ' + S + '/></g>'
                 '<g data-from="6"><path d="M60 360 H320" ' + S + '/><circle cx="320" cy="360" r="6" class="dot"/></g>'),
    "eye-whole": ('<circle cx="70" cy="190" r="46" ' + S + '/><g data-from="1"><circle cx="270" cy="190" r="16" class="dot"/><path d="M270 164 V150 M270 230 V244 M244 190 H230 M296 190 H310" class="arc" ' + S + '/></g>'
                  '<g data-from="2"><path d="M255 190 L116 160 M255 190 L116 220" class="arc dash" ' + S + '/></g>'
                  '<g data-from="3"><path d="M70 144 A46 46 0 0 1 70 236" class="dot" ' + S + '/></g>'
                  '<g data-from="4"><circle cx="190" cy="300" r="24" ' + S + '/><path d="M190 300 V284 M190 300 H202" class="arc" ' + S + '/></g>'
                  '<g data-from="5"><path d="M255 190 L200 120 M255 190 L200 260 M200 120 V260" class="arc" ' + S + '/></g>'),
    "eye-sharp": ('<g data-from="1"><rect x="40" y="60" width="60" height="60" rx="3" ' + S + '/><path d="M40 80 H100 M40 100 H100 M60 60 V120 M80 60 V120" class="arc" ' + S + '/></g>'
                  '<g data-from="2"><rect x="150" y="60" width="150" height="150" rx="3" class="arc" ' + S + '/><path d="M150 110 H300 M150 160 H300 M200 60 V210 M250 60 V210" class="arc" ' + S + '/></g>'
                  '<g data-from="3"><rect x="40" y="250" width="14" height="14" class="dot"/><rect x="220" y="240" width="60" height="60" rx="3" ' + S + '/></g>'
                  '<g data-from="4"><path d="M60 330 H110 M60 346 H130 M60 362 H90" class="arc" ' + S + '/></g>'
                  '<g data-from="5"><circle cx="270" cy="345" r="12" ' + S + '/><circle cx="270" cy="345" r="4" class="dot"/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("eye-orbits", x("High and low: two ways to watch the Earth", "Arriba y abajo: dos formas de vigilar la Tierra"),
       x("Some weather satellites hover over one region. Others circle from pole to pole. NOAA flies both kinds.", "Algunos satélites del tiempo se quedan sobre una región. Otros giran de polo a polo. La NOAA vuela los dos tipos."),
       ((x("Staying put", "Quedarse en un sitio"), x("NOAA's GOES satellites keep their positions over specific parts of Earth because they orbit at a speed equal to Earth's rotation. This gives them continuous coverage of one area.", "Los satélites GOES de la NOAA mantienen su posición sobre partes concretas de la Tierra porque orbitan a una velocidad igual a la rotación de la Tierra. Así vigilan una misma zona sin parar."), ()),
        (x("A long way up", "Muy arriba"), x("They orbit 22,236 miles above Earth's equator, which is about 35,800 kilometers.", "Orbitan a 22,236 millas sobre el ecuador de la Tierra, unos 35,800 kilómetros."), ()),
        (x("Half the globe", "La mitad del globo"), x("GOES East and GOES West together watch over more than half the globe, from the west coast of Africa to New Zealand and from near the Arctic Circle to the Antarctic Circle.", "GOES Este y GOES Oeste juntos vigilan más de la mitad del globo, desde la costa oeste de África hasta Nueva Zelanda y desde cerca del Círculo Polar Ártico hasta el Círculo Polar Antártico."), ()),
        (x("Pole to pole", "De polo a polo"), x("NOAA's JPSS satellites orbit Earth from pole to pole 14 times a day. That ensures full global coverage twice daily.", "Los satélites JPSS de la NOAA orbitan la Tierra de polo a polo 14 veces al día. Así cubren todo el planeta dos veces al día."), ()),
        (x("Two jobs", "Dos trabajos"), x("The GOES imager can show hurricanes and severe storms as often as every 30 seconds. The polar satellites see the whole planet twice a day. One watches a region often, the other watches everywhere less often.", "El generador de imágenes de GOES puede mostrar huracanes y tormentas fuertes cada 30 segundos. Los satélites polares ven todo el planeta dos veces al día. Uno vigila una región a menudo, el otro vigila todas partes con menos frecuencia."), ())),
       ((x("How high do the GOES satellites orbit?", "¿A qué altura orbitan los satélites GOES?"), (x("22,236 miles above the equator", "22,236 millas sobre el ecuador"), x("About 400 miles above the Earth", "Unas 400 millas sobre la Tierra"), x("Just above the tops of the clouds", "Justo por encima de las nubes más altas")), 0, x("Step 2 gives 22,236 miles.", "El paso 2 da 22,236 millas.")),
        (x("How many times a day do JPSS satellites orbit from pole to pole?", "¿Cuántas veces al día orbitan de polo a polo los satélites JPSS?"), (x("14 times", "14 veces"), x("Once", "Una vez"), x("60 times", "60 veces")), 0, x("NOAA says 14 times a day.", "La NOAA dice 14 veces al día.")),
        (x("How often does the polar system give full global coverage?", "¿Cada cuánto da el sistema polar cobertura global completa?"), (x("Twice a day", "Dos veces al día"), x("Every 30 seconds", "Cada 30 segundos"), x("Once a month", "Una vez al mes")), 0, x("Twice daily is the polar number. Every 30 seconds is the GOES imager.", "Dos veces al día es la cifra polar. Cada 30 segundos es la del generador de imágenes de GOES."))),
       (GEO, JPSS)),
    _l("eye-sync", x("Landsat 9: a clockwork orbit", "Landsat 9: una órbita de reloj"),
       x("Landsat 9 flies a very regular path. USGS gives its numbers, and they show how a mapping satellite is planned.", "Landsat 9 vuela por un camino muy regular. El USGS da sus cifras, y muestran cómo se planea un satélite cartográfico."),
       ((x("Launched in 2021", "Lanzado en 2021"), x("Landsat 9 launched on September 27, 2021.", "Landsat 9 se lanzó el 27 de septiembre de 2021."), ()),
        (x("A special orbit", "Una órbita especial"), x("USGS says it orbits Earth in a sun synchronous, near polar orbit, tilted 98.2 degrees to the equator.", "El USGS dice que orbita la Tierra en una órbita sincrónica con el Sol y casi polar, inclinada 98.2 grados respecto al ecuador."), ()),
        (x("Height and lap time", "Altura y tiempo de vuelta"), x("It flies at an altitude of 705 kilometers, or 438 miles, and completes one Earth orbit every 99 minutes.", "Vuela a una altitud de 705 kilómetros, o 438 millas, y completa una órbita a la Tierra cada 99 minutos."), ()),
        (x("The same clock time", "La misma hora del reloj"), x("USGS gives its equatorial crossing time as 10:12 a.m., give or take 5 minutes. That time is a fixed part of the plan.", "El USGS da su hora de cruce del ecuador como las 10:12 a.m., con 5 minutos de margen. Esa hora es una parte fija del plan."), ()),
        (x("Coming back", "Volver al mismo sitio"), x("Landsat 9 has a 16 day repeat cycle. Its neighboring paths overlap by 7 percent at the equator and by about 85 percent at extreme latitudes.", "Landsat 9 tiene un ciclo de repetición de 16 días. Sus pasadas vecinas se solapan un 7 por ciento en el ecuador y cerca de un 85 por ciento en latitudes extremas."), ())),
       ((x("How long does one Landsat 9 orbit take?", "¿Cuánto dura una órbita de Landsat 9?"), (x("About 99 minutes", "Unos 99 minutos"), x("About 24 hours or one day", "Unas 24 horas o un día"), x("About 16 days per lap", "Unos 16 días por vuelta")), 0, x("The 16 days is the repeat cycle, not one lap.", "Los 16 días son el ciclo de repetición, no una vuelta.")),
        (x("What is Landsat 9's equatorial crossing time?", "¿Cuál es la hora de cruce del ecuador de Landsat 9?"), (x("10:12 a.m., give or take 5 minutes", "10:12 a.m., con 5 minutos de margen"), x("Midnight, give or take 5 minutes", "Medianoche, con 5 minutos más o menos"), x("It shifts to a new time every hour", "Cambia a una hora nueva cada hora")), 0, x("USGS lists 10:12 a.m.", "El USGS indica las 10:12 a.m.")),
        (x("What kind of orbit does USGS say Landsat 9 flies?", "¿Qué tipo de órbita dice el USGS que sigue Landsat 9?"), (x("Sun synchronous and near polar", "Sincrónica con el Sol y casi polar"), x("Geostationary, fixed over the equator", "Geoestacionaria, fija sobre el ecuador"), x("A looping orbit around the Moon", "Una órbita en bucle alrededor de la Luna")), 0, x("Step 2 quotes USGS.", "El paso 2 cita al USGS."))),
       (LS9,)),
    _l("eye-weather", x("Eyes on storms and weather", "Ojos sobre tormentas y tiempo"),
       x("The GOES imager and its lightning sensor watch storms form. The polar satellites feed the forecast models.", "El generador de imágenes de GOES y su sensor de rayos vigilan cómo se forman las tormentas. Los satélites polares alimentan los modelos de pronóstico."),
       ((x("East and West", "Este y Oeste"), x("NOAA says GOES 19 operates as its GOES East satellite and GOES 18 is its operational GOES West satellite.", "La NOAA dice que GOES 19 funciona como su satélite GOES Este y que GOES 18 es su satélite operativo GOES Oeste."), ()),
        (x("A faster camera", "Una cámara más rápida"), x("The imager scans five times faster, with four times the resolution and three times the number of channels of earlier GOES satellites.", "El generador de imágenes explora cinco veces más rápido, con cuatro veces la resolución y tres veces el número de canales de los GOES anteriores."), ()),
        (x("Hurricanes", "Huracanes"), x("NOAA lists improved hurricane track and intensity forecasts among the benefits. The imager shows hurricanes and severe storms as frequently as every 30 seconds.", "La NOAA incluye entre los beneficios mejores pronósticos de la trayectoria y la intensidad de los huracanes. El generador de imágenes muestra huracanes y tormentas fuertes con una frecuencia de hasta cada 30 segundos."), ()),
        (x("Lightning Mapper", "Mapeador de rayos"), x("The Lightning Mapper is the first operational lightning mapper flown in geostationary orbit. It measures both in cloud and cloud to ground lightning, and rising lightning can signal a developing severe storm.", "El Mapeador de rayos es el primer mapeador de rayos operativo en órbita geoestacionaria. Mide los rayos dentro de la nube y los que caen a tierra, y un aumento de rayos puede anunciar una tormenta fuerte en desarrollo."), ()),
        (x("Feeding the forecast", "Alimentar el pronóstico"), x("NOAA says the polar JPSS satellites provide the majority of data that informs numerical weather forecasting in the U.S. They also make critical observations during hurricanes and blizzards.", "La NOAA dice que los satélites polares JPSS dan la mayoría de los datos que alimentan el pronóstico numérico del tiempo en EE. UU. También hacen observaciones críticas durante huracanes y ventiscas."), ()),
        (x("Watching the Sun too", "Vigilar también el Sol"), x("GOES also monitors space weather: solar eruptions, energetic particles and magnetic field changes that can affect power, communications, navigation and satellites.", "GOES también vigila el clima espacial: erupciones solares, partículas energéticas y cambios del campo magnético que pueden afectar la electricidad, las comunicaciones, la navegación y los satélites."), ())),
       ((x("How often can the GOES imager show a hurricane?", "¿Cada cuánto puede mostrar un huracán el generador de imágenes de GOES?"), (x("As often as every 30 seconds", "Hasta cada 30 segundos"), x("Only about once every week", "Solo una vez por semana más o menos"), x("Only during the night hours", "Solo durante las horas de la noche")), 0, x("Step 3 says as frequently as every 30 seconds.", "El paso 3 dice hasta cada 30 segundos.")),
        (x("What does the Lightning Mapper measure?", "¿Qué mide el Mapeador de rayos?"), (x("In cloud and cloud to ground lightning", "Rayos dentro de la nube y de la nube a tierra"), x("The height of ocean waves and tides", "La altura de las olas y las mareas del océano"), x("City lights seen from space at night", "Las luces de las ciudades vistas desde el espacio de noche")), 0, x("Both kinds of lightning, as step 4 says.", "Los dos tipos de rayos, como dice el paso 4.")),
        (x("What do the polar JPSS satellites mainly provide to U.S. forecasting?", "¿Qué aportan principalmente los satélites polares JPSS al pronóstico de EE. UU.?"), (x("Most of the data for numerical forecasts", "La mayoría de los datos de los pronósticos numéricos"), x("Only the photos shown on TV weather maps", "Solo las fotos que se ven en los mapas del clima de la tele"), x("Only the names given to storms each year", "Solo los nombres que se dan a las tormentas cada año")), 0, x("NOAA says the majority of data that informs numerical weather forecasting.", "La NOAA dice la mayoría de los datos que alimentan el pronóstico numérico."))),
       (GEO, JPSS)),
    _l("eye-land", x("Landsat: land change since 1972", "Landsat: el cambio de la tierra desde 1972"),
       x("Landsat is the longest running record of Earth's land seen from space, and anyone can use it.", "Landsat es el registro más largo de la tierra vista desde el espacio, y cualquiera puede usarlo."),
       ((x("The first Landsat", "El primer Landsat"), x("The first Landsat launched on July 23, 1972, under the name Earth Resources Technology Satellite. It was later renamed Landsat 1. USGS says Landsat satellites have continuously acquired images of Earth's land surface since 1972.", "El primer Landsat se lanzó el 23 de julio de 1972 con el nombre de Satélite Tecnológico de Recursos de la Tierra. Más tarde se renombró Landsat 1. El USGS dice que los satélites Landsat han tomado imágenes continuas de la superficie terrestre desde 1972."), ()),
        (x("A family of satellites", "Una familia de satélites"), x("NASA says eight Landsat satellites have launched successfully. Landsat 6 failed to reach orbit in 1993, and Landsat 5 operated for 28 years and 10 months.", "La NASA dice que ocho satélites Landsat se han lanzado con éxito. Landsat 6 no llegó a la órbita en 1993, y Landsat 5 funcionó durante 28 años y 10 meses."), ()),
        (x("What it sees", "Qué ve"), x("Landsat captures visible and near infrared light. Landsats 8 and 9 add three shortwave infrared bands and two thermal infrared bands.", "Landsat capta luz visible e infrarroja cercana. Landsat 8 y 9 añaden tres bandas de infrarrojo de onda corta y dos de infrarrojo térmico."), ()),
        (x("Change over time", "Cambio a lo largo del tiempo"), x("NASA says researchers have used Landsat's archive to study how cities have grown and coastlines have shifted. One example is a 1985 to 2025 series of the Chaco region of Paraguay showing deforestation.", "La NASA dice que los investigadores han usado el archivo de Landsat para estudiar cómo han crecido las ciudades y cómo se han movido las costas. Un ejemplo es una serie de 1985 a 2025 de la región del Chaco en Paraguay que muestra deforestación."), ()),
        (x("Free for everyone", "Gratis para todos"), x("Access to Landsat data became free and open in 2008. NASA says the free and public data contributed an estimated $25.6 billion to the U.S. economy in 2023 alone.", "El acceso a los datos de Landsat se volvió gratuito y abierto en 2008. La NASA dice que los datos gratuitos y públicos aportaron unos 25,600 millones de dólares a la economía de EE. UU. solo en 2023."), ()),
        (x("What comes next", "Lo que viene"), x("NASA says Landsat 9 reached its five year design life on September 27, 2026. Landsat 10 is expected to launch in 2031.", "La NASA dice que Landsat 9 cumplió su vida de diseño de cinco años el 27 de septiembre de 2026. Se espera que Landsat 10 se lance en 2031."), ())),
       ((x("When did Landsat 1 launch?", "¿Cuándo se lanzó Landsat 1?"), (x("July 23, 1972", "23 de julio de 1972"), x("September 27, 2021", "27 de septiembre de 2021"), x("February 2015", "Febrero de 2015")), 0, x("Step 1 gives July 23, 1972.", "El paso 1 da el 23 de julio de 1972.")),
        (x("When did Landsat data become free and open?", "¿Cuándo se volvieron gratuitos y abiertos los datos de Landsat?"), (x("2008", "2008"), x("1972", "1972"), x("2031", "2031")), 0, x("Step 5 says 2008.", "El paso 5 dice 2008.")),
        (x("What happened to Landsat 6?", "¿Qué le pasó a Landsat 6?"), (x("It failed to reach orbit in 1993", "No llegó a la órbita en 1993"), x("It flew for 28 years and was retired", "Voló durante 28 años y se retiró"), x("It is the newest one in the series", "Es la más nueva de la serie")), 0, x("Step 2 says it failed to reach orbit.", "El paso 2 dice que no llegó a la órbita."))),
       (LSMIS, LSNASA, LS9)),
    _l("eye-whole", x("EPIC: the whole Earth at once", "EPIC: toda la Tierra de una vez"),
       x("One camera a million miles away can fit the whole Earth in a single frame.", "Una cámara a un millón de millas puede meter toda la Tierra en una sola imagen."),
       ((x("Far away", "Muy lejos"), x("NOAA's DSCOVR spacecraft sits at the Earth Sun Lagrange 1 point, approximately one million miles from Earth. It was launched in February 2015.", "La nave DSCOVR de la NOAA está en el punto de Lagrange 1 Tierra Sol, a aproximadamente un millón de millas de la Tierra. Se lanzó en febrero de 2015."), ()),
        (x("The neutral point", "El punto neutral"), x("NOAA describes L1 as the neutral gravity point between the Earth and the Sun.", "La NOAA describe L1 como el punto neutral de gravedad entre la Tierra y el Sol."), ()),
        (x("EPIC", "EPIC"), x("EPIC is a 10 channel camera on DSCOVR. NASA says it provides 10 narrow band spectral images of the entire sunlit face of Earth, from sunrise to sunset.", "EPIC es una cámara de 10 canales en DSCOVR. La NASA dice que da 10 imágenes espectrales de banda estrecha de toda la cara iluminada de la Tierra, del amanecer al atardecer."), ()),
        (x("How often", "Cada cuánto"), x("EPIC takes full globe images every 60 to 100 minutes.", "EPIC toma imágenes del globo completo cada 60 a 100 minutos."), ()),
        (x("A small field of view", "Un campo de visión pequeño"), x("EPIC's field of view is 0.62 degrees, enough to frame the whole Earth. Seen from L1, Earth looks between 0.45 and 0.53 degrees wide over the 6 month orbit around L1.", "El campo de visión de EPIC es de 0.62 grados, suficiente para encuadrar toda la Tierra. Vista desde L1, la Tierra parece medir entre 0.45 y 0.53 grados a lo largo de la órbita de 6 meses alrededor de L1."), ())),
       ((x("Where is the DSCOVR spacecraft?", "¿Dónde está la nave DSCOVR?"), (x("At the Earth Sun L1 point", "En el punto L1 Tierra Sol"), x("In low orbit with the station", "En órbita baja con la estación"), x("On the Moon", "En la Luna")), 0, x("Step 1 puts it at Lagrange 1.", "El paso 1 la sitúa en Lagrange 1.")),
        (x("How often does EPIC take a full globe image?", "¿Cada cuánto toma EPIC una imagen del globo completo?"), (x("Every 60 to 100 minutes", "Cada 60 a 100 minutos"), x("Every 30 seconds, nonstop", "Cada 30 segundos, sin parar"), x("Only about once every year", "Solo una vez al año más o menos")), 0, x("Step 4 gives 60 to 100 minutes.", "El paso 4 da 60 a 100 minutos.")),
        (x("What part of Earth does EPIC image?", "¿Qué parte de la Tierra capta EPIC?"), (x("The entire sunlit face", "Toda la cara iluminada"), x("Only the two polar regions", "Solo las dos regiones polares"), x("Only the dark night side", "Solo el lado oscuro de la noche")), 0, x("Step 3 says the entire sunlit face.", "El paso 3 dice toda la cara iluminada."))),
       (EPIC, DSC)),
    _l("eye-sharp", x("What resolution means", "Qué significa la resolución"),
       x("A picture is made of tiny squares. How much ground one square covers is its resolution.", "Una imagen está hecha de cuadritos. La cantidad de suelo que cubre uno de ellos es su resolución."),
       ((x("A pixel on the ground", "Un píxel en el suelo"), x("NASA says near the equator each pixel of EPIC's picture projects to about 8 by 8 kilometers on the ground. Its detector has 2048 by 2048 pixels.", "La NASA dice que cerca del ecuador cada píxel de la imagen de EPIC se proyecta en unos 8 por 8 kilómetros en el suelo. Su detector tiene 2048 por 2048 píxeles."), ()),
        (x("Landsat looks closer", "Landsat mira de cerca"), x("Landsat 9's Operational Land Imager has a maximum ground sampling distance of 30 meters for most bands and 15 meters for its panchromatic band. Its thermal sensor has 100 meters.", "El Generador de imágenes terrestres operativo de Landsat 9 tiene una distancia máxima de muestreo en el suelo de 30 metros en la mayoría de sus bandas y de 15 metros en su banda pancromática. Su sensor térmico tiene 100 metros."), ()),
        (x("Averaging pixels", "Promediar píxeles"), x("On board, EPIC averages four pixels together, so the images it sends down are 1024 by 1024 and have an estimated optical resolution of about 24 by 24 kilometers.", "A bordo, EPIC promedia cuatro píxeles, así que las imágenes que envía son de 1024 por 1024 y tienen una resolución óptica estimada de unos 24 por 24 kilómetros."), ()),
        (x("Better over time", "Mejor con el tiempo"), x("NOAA says the GOES imager has four times the resolution and three times the number of channels of earlier GOES satellites.", "La NOAA dice que el generador de imágenes de GOES tiene cuatro veces la resolución y tres veces el número de canales de los GOES anteriores."), ()),
        (x("More than sharpness", "Más que nitidez"), x("Landsat 9 collects 11 bands, nine from its land imager and two from its thermal sensor. EPIC takes 10 narrow bands. Each band is a different slice of light.", "Landsat 9 reúne 11 bandas, nueve de su generador de imágenes terrestres y dos de su sensor térmico. EPIC toma 10 bandas estrechas. Cada banda es una porción distinta de luz."), ())),
       ((x("About how much ground does one EPIC pixel cover near the equator?", "¿Cuánto suelo cubre aproximadamente un píxel de EPIC cerca del ecuador?"), (x("About 8 by 8 kilometers", "Unos 8 por 8 kilómetros"), x("About 30 by 30 meters", "Unos 30 por 30 metros"), x("About 100 by 100 meters", "Unos 100 por 100 metros")), 0, x("The 30 and 100 meters are Landsat's.", "Los 30 y 100 metros son de Landsat.")),
        (x("What ground sampling distance does Landsat 9 reach for most bands?", "¿Qué distancia de muestreo en el suelo alcanza Landsat 9 en la mayoría de sus bandas?"), (x("30 meters", "30 metros"), x("24 kilometers", "24 kilómetros"), x("8 kilometers", "8 kilómetros")), 0, x("Step 2 gives 30 meters.", "El paso 2 da 30 metros.")),
        (x("How many bands does Landsat 9 collect in total?", "¿Cuántas bandas reúne Landsat 9 en total?"), (x("11", "11"), x("2", "2"), x("1024", "1024")), 0, x("Nine plus two, as step 5 says.", "Nueve más dos, como dice el paso 5."))),
       (LS9, EPIC, GEO)),
)

# (term, lesson slug, step index from 0, Spanish name): each is defined in its own words by that step
GLOSSARY = (
    ("Sun synchronous orbit", "eye-sync", 1, "Órbita sincrónica con el Sol"),
    ("Lightning Mapper", "eye-weather", 3, "Mapeador de rayos"),
    ("Landsat", "eye-land", 0, "Landsat"),
    ("EPIC", "eye-whole", 2, "EPIC"),
    ("Ground pixel", "eye-sharp", 0, "Píxel en el suelo"),
)

ES["Satellites that watch the Earth"] = "Satélites que vigilan la Tierra"
ES["How satellites high and low see the weather and the land, from NOAA, NASA and USGS pages."] = "Cómo ven el tiempo y la tierra los satélites altos y bajos, según páginas de la NOAA, la NASA y el USGS."
UI_ES = {"Satellites that watch the Earth": "Satélites que vigilan la Tierra"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Satellites that watch the Earth lessons (academy_eyes.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-eyes.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
