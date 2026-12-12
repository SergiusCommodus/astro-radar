"""Writes data/es/89-visitors.json: the Spanish for data/visitors.json (Phase 7 M8), by hand, tip by tip and place by place (never word by word).
Run from the repository root: python scripts/make_es_visitors.py"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = json.loads((ROOT / "data/visitors.json").read_text(encoding="utf-8"))

TIPS = [
    "La carretera de Playalinda Beach se cierra a autos, peatones y bicicletas 30 minutos antes del despegue y reabre justo después de un lanzamiento o de una cancelación confirmada.",
    "El parque recomienda llegar con unas horas de anticipación. Puede pausar la entrada cuando está lleno, y los lanzamientos deben caer dentro del horario del parque (de 6 AM a 8 PM en verano, de 6 AM a 6 PM en invierno).",
    "Durante los lanzamientos, estaciona solo en los estacionamientos de la playa. La NASA puede poner bloqueos o cerrar sus zonas del parque en cualquier momento, y los miradores del distrito de Playalinda se cierran.",
    "Planea llegar unas horas antes del intento. Los estacionamientos para ver el lanzamiento, y los accesos a la playa en Cape Canaveral y Cocoa Beach, se llenan temprano.",
    "Estacionarse en los hombros de las carreteras y en las calzadas se describe como extremadamente peligroso y está estrictamente prohibido. Cuidado con los peatones y los ciclistas, sobre todo en la US 1 y la A1A.",
    "Titusville puede cerrar todos los carriles del puente A. Max Brewer a los vehículos durante cerca de una hora después del despegue para que la gente cruce a pie; también puede cerrarlo antes del lanzamiento.",
    "La ruta de salida de esa página, escrita para una misión grande, enviaba el tráfico al este por la SR 528 hasta la A1A Sur y luego por la SR 520. Los planes de la policía local llegan más cerca del día del lanzamiento.",
    "La mayor parte del estacionamiento público del condado de Brevard es gratuito y por orden de llegada. Cocoa Beach e Indialantic tienen estacionamientos de pago, y los autos dejados en negocios para ir a la playa se remolcan.",
    "Canaveral National Seashore es tierra federal y el Servicio de Parques Nacionales decide lanzamiento por lanzamiento si sigue abierto. Los detalles de Jetty Park para un lanzamiento están en el sitio de Port Canaveral.",
    "El tráfico alrededor de la Space Coast y del complejo de visitantes aumenta hacia la hora del lanzamiento. Deja tiempo extra para estacionar, entrar, la revisión de bolsas y el paseo o el autobús hasta tu lugar.",
    "Llega lo antes posible, guarda el código de barras de tu boleto sin conexión porque la señal es débil, y no esperes reembolso por llegar tarde. No se permiten neveras rígidas, vidrio ni alcohol.",
    "La página de lanzamientos dice que Space Launch Delta 45 publica las áreas de peligro y los cierres del espacio aéreo de cada lanzamiento, y que quienes navegan o vuelan deben revisarlos en los días de lanzamiento.",
    "Los cierres de Boca Chica Beach y de la autopista estatal 4 se fijan por órdenes de la ciudad o del condado, a menudo con un día principal y un día alterno. Revisa la página de acceso a la playa y a la carretera de la ciudad.",
    "Envía el mensaje BEACH al 1 866 513 3475 para recibir avisos del acceso a la playa. Durante los cierres, la página remite a los accesos 3, 4 y 5 de la playa del condado en South Padre Island.",
    "El condado de Cameron publica avisos públicos de los cierres de la autopista 4 y de Boca Chica Beach, unos marcados como programados y otros solo como posibles, y también ofrece el servicio de alertas por mensaje de texto.",
]
WHAT = {
    "Cocoa Beach | Oceanfront resort at 1600 N. Atlantic Avenue; its site does not mention launches.": "Resort frente al mar en 1600 N. Atlantic Avenue; su sitio no menciona los lanzamientos.",
    "Cocoa Beach | Resort hotel with two bedroom suites at 3550 N Atlantic Ave; its page mentions a shuttle to Cocoa Beach Pier from which to view SpaceX launches.": "Hotel resort con suites de dos habitaciones en 3550 N Atlantic Ave; su página menciona un transporte al muelle de Cocoa Beach para ver los lanzamientos de SpaceX.",
    "Cape Canaveral | Beachside RV and tent campground with cabins and a fishing pier, run by Port Canaveral; store at 9035 Campground Circle.": "Campamento para casas rodantes y tiendas junto a la playa, con cabañas y un muelle de pesca, administrado por Port Canaveral; tienda en 9035 Campground Circle.",
    "Cape Canaveral | Waterfront seafood restaurant at 500 Glen Cheek Dr, open daily for breakfast, lunch and dinner per its site.": "Restaurante de mariscos frente al agua en 500 Glen Cheek Dr, abierto a diario para desayuno, almuerzo y cena según su sitio.",
    "Port Canaveral | Seafood and oyster bar; a photo caption on its site says See the Falcon 9. Hours listed 11am to 8:30pm Sun to Thu, 9pm Fri and Sat.": "Bar de mariscos y ostras; el pie de una foto de su sitio menciona al Falcon 9. Horario: de 11 am a 8:30 pm de domingo a jueves, hasta las 9 pm viernes y sábado.",
    "Cocoa Beach | Beachside seafood, cocktails and live music venue; no address or hours on the page I read.": "Local junto a la playa con mariscos, cócteles y música en vivo; la página que leímos no da dirección ni horario.",
    "Cocoa Beach | Landmark pier about 800 feet over the ocean with restaurants, bars, arcade and shops at 401 Meade Ave.": "Muelle emblemático de unos 800 pies sobre el mar, con restaurantes, bares, salón de juegos y tiendas, en 401 Meade Ave.",
    "Cocoa Beach | German and continental restaurant with a ticketed jazz club at 7 N Orlando Ave; open Wednesday to Sunday per its site.": "Restaurante alemán y continental con un club de jazz de entrada de pago en 7 N Orlando Ave; abierto de miércoles a domingo según su sitio.",
    "Titusville | Craft brewery and taproom with food at 5220 S. Washington Avenue, brewing in Titusville since 2014 per its site.": "Cervecería artesanal con sala de degustación y comida en 5220 S. Washington Avenue; según su sitio elabora cerveza en Titusville desde 2014.",
    "Merritt Island | Restaurant at a marina on South Banana River Drive; restaurant hours Wednesday to Sunday 11:30am to 8:30pm per its site.": "Restaurante en una marina de South Banana River Drive; según su sitio abre de miércoles a domingo de 11:30 am a 8:30 pm.",
}
TITLES = {
    "Rocket Launch Viewing, Canaveral National Seashore (U.S. National Park Service)": "Cómo ver un lanzamiento, Canaveral National Seashore (Servicio de Parques Nacionales de EE. UU.)",
    "Artemis, Book Your Trip, Visit Space Coast": "Artemis, reserva tu viaje, Visit Space Coast",
    "Visitor Information, Visit Space Coast": "Información para visitantes, Visit Space Coast",
    "Preparing for Launch Days, Official Kennedy Space Center": "Cómo prepararse para los días de lanzamiento, sitio oficial del Kennedy Space Center",
    "Rocket Launch Schedule & Countdown | Space Coast": "Calendario y cuenta regresiva de lanzamientos | Space Coast",
    "Beach and Road Access, City of Starbase": "Acceso a la playa y a la carretera, Ciudad de Starbase",
    "Boca Chica & Highway 4 Closures Information, Cameron County": "Información de los cierres de Boca Chica y la autopista 4, Condado de Cameron",
}
MESES = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December"
DATE = rf"(?P<mesl>{MESES}) (?P<d>\d{{1,2}}), (?P<y>\d{{4}})"


def title_key(t):
    return re.sub(r"\s+-\s+", ", ", t)


def main():
    ex = {}
    for t, es in zip([x for x in V["traffic"]], TIPS):
        ex[t["tip"]] = es
    assert len(V["traffic"]) == len(TIPS)
    for x in V["stay"] + V["eat"]:
        k = f'{x["town"]} | {x["what"]}'
        assert k in WHAT, k
        ex[f'{x["town"]} · {x["what"]}'] = f'{x["town"]} · {WHAT[k]}'
    for x in V["traffic"]:
        k = title_key(x["title"])
        assert k in TITLES, k
        ex[k] = TITLES[k]
    ex.update({
        "Launch day traffic and parking": "Tráfico y estacionamiento el día del lanzamiento",
        "Only what the official pages above say, in our words. Closures change launch by launch: check the source on the day.":
            "Solo lo que dicen las páginas oficiales citadas, en nuestras palabras. Los cierres cambian de un lanzamiento a otro: revisa la fuente ese día.",
        "Where to eat and stay": "Dónde comer y dónde alojarse",
        "Stay": "Alojamiento", "Eat": "Comer",
        "A short list, not a complete or ranked one: each place is here because its own website says what it is, and none paid to be listed. We copy no ratings or reviews. Check hours and availability with the place.":
            "Una lista corta, ni completa ni ordenada por calidad: cada lugar está aquí porque su propio sitio web dice qué es, y ninguno pagó por aparecer. No copiamos calificaciones ni reseñas. Confirma horarios y disponibilidad con el lugar.",
        "Map of the viewing places on this page around the launch pad, numbered as the list below it":
            "Mapa de los lugares para ver el lanzamiento de esta página, alrededor de la plataforma, numerados como la lista de abajo",
    })
    pats = [
        [rf", read {DATE}\.", ", leído el {d} de {mesl} de {y}."],
        [rf"Read {DATE}", "Leído el {d} de {mesl} de {y}"],
        [r"Every place below, numbered as the list is, around (?P<pad>.+)\. Each place has its own OpenStreetMap link\.",
         "Todos los lugares de abajo, numerados como la lista, alrededor de {pad}. Cada lugar tiene su propio enlace de OpenStreetMap."],
        ["Source: ", "Fuente: "],
    ]
    out = {"_note": "Space Coast visitors (Phase 7 M8): made by scripts/make_es_visitors.py from data/visitors.json.", "exact": ex, "patterns": pats}
    (ROOT / "data/es/89-visitors.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(ex), "texts")


if __name__ == "__main__":
    main()
