#!/usr/bin/env python3
"""Writes data/es/97-localnotes.json: the Spanish of data/local_notes.json (Phase 16 B3), by hand below, keyed by the English text. Run after editing a note."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
notes = json.loads((ROOT / "data/local_notes.json").read_text(encoding="utf-8"))["notes"]
ES = {
 "Local notes": "Notas locales",
 "Only what the pages above say, in our words. Closures change from launch to launch: check the source on the day.": "Solo lo que dicen las páginas de arriba, con nuestras palabras. Los cierres cambian de un lanzamiento a otro: consulta la fuente el mismo día.",
 "Road and beach closures": "Cierres de carreteras y playas",
 "Cameron County and the City of Starbase announce closures of State Highway 4 and Boca Chica Beach as formal orders. The city's page shows the beach and road status right now and lists past orders by date. Text BEACH to 866 513 3475 for updates. Neither page says how far ahead a notice comes, so look again on the day you go.":
  "El condado de Cameron y la ciudad de Starbase anuncian los cierres de la carretera estatal 4 y de la playa de Boca Chica como órdenes formales. La página de la ciudad muestra el estado actual de la playa y la carretera y enumera las órdenes pasadas por fecha. Envía el texto BEACH al 866 513 3475 para recibir novedades. Ninguna de las dos páginas dice con cuánta anticipación se avisa, así que vuelve a mirar el día que vayas.",
 "If the beach is closed": "Si la playa está cerrada",
 "During a closure the city's page points visitors to Cameron County Beach Access 3, 4, 4 West or 5 West on South Padre Island.":
  "Durante un cierre, la página de la ciudad dirige a los visitantes a los accesos a la playa 3, 4, 4 Oeste o 5 Oeste del condado de Cameron, en la isla South Padre.",
 "Fog and low cloud": "Niebla y nubes bajas",
 "The National Weather Service office for Los Angeles and Oxnard writes a forecast discussion each day that describes coastal low cloud and fog, including for Santa Maria. Read it the day you go. Our Look Up estimate does not count clouds, so low cloud can hide a launch that the estimate says is in view.":
  "La oficina del Servicio Meteorológico Nacional de Los Ángeles y Oxnard escribe cada día una discusión del pronóstico que describe las nubes bajas y la niebla de la costa, también para Santa María. Léela el día que vayas. Nuestra estimación de Mira arriba no cuenta las nubes, así que una nube baja puede ocultar un lanzamiento que la estimación dice que se ve.",
 "Twilight timing": "Hora del crepúsculo",
 "Civil twilight is when the sun's center is up to 6 degrees below the horizon, nautical twilight up to 12 degrees and astronomical twilight up to 18 degrees. A launch in the hour after sunset or before sunrise can climb into sunlight above a darker sky, which is when Look Up rates a plume most likely to stand out.":
  "El crepúsculo civil es cuando el centro del sol está hasta 6 grados bajo el horizonte, el náutico hasta 12 grados y el astronómico hasta 18 grados. Un lanzamiento en la hora posterior a la puesta del sol o anterior a la salida puede subir a la luz del sol sobre un cielo más oscuro, que es cuando Mira arriba califica una estela con más probabilidad de destacar.",
 "What we could not read": "Lo que no pudimos leer",
 "The base's own website did not answer our reader, so no official page on public viewing places or base access is shown here. Check vandenberg.spaceforce.mil before you go.":
  "El sitio web de la propia base no respondió a nuestro lector, así que aquí no se muestra ninguna página oficial sobre lugares públicos de observación ni acceso a la base. Consulta vandenberg.spaceforce.mil antes de ir.",
 "Playalinda Beach": "Playa Playalinda",
 "The road to the parking lots at Playalinda Beach closes 30 minutes before liftoff and reopens right after a launch or a confirmed cancellation. The park is open 6 AM to 8 PM in summer and 6 AM to 6 PM in winter, only the marked lots may be used, NASA can close parts of the park without notice, and entry can stop when the park is full.":
  "La carretera a los estacionamientos de la playa Playalinda cierra 30 minutos antes del despegue y reabre justo después de un lanzamiento o de una cancelación confirmada. El parque abre de 6 AM a 8 PM en verano y de 6 AM a 6 PM en invierno, solo se pueden usar los estacionamientos señalados, la NASA puede cerrar partes del parque sin aviso y la entrada puede detenerse cuando el parque está lleno.",
 "Kennedy Space Center Visitor Complex": "Complejo de Visitantes del Centro Espacial Kennedy",
 "The viewing areas are the main Visitor Complex, the Banana Creek area and the Gantry, and any of them may be unavailable for a given launch. The Gantry is not open for launches from pads 39A or 39B. Secure viewing sites are reached by the Visitor Complex's buses, not by your own car, and seating is first come, first served. NASA says the Visitor Complex opens at 9 AM.":
  "Las zonas de observación son el Complejo de Visitantes principal, el área de Banana Creek y el Gantry, y cualquiera puede no estar disponible en un lanzamiento dado. El Gantry no abre para los lanzamientos desde las plataformas 39A o 39B. A los sitios de observación seguros se llega en los autobuses del Complejo de Visitantes, no en tu propio auto, y los asientos son por orden de llegada. La NASA dice que el Complejo de Visitantes abre a las 9 AM.",
 "Roads and parking": "Carreteras y estacionamiento",
 "NASA warns of heavy traffic on launch days and asks visitors to follow the directions of security, police and emergency staff. It names Marina Park, Jetty Park, the Cocoa Beach Pier and Space View Park as public places to park and watch.":
  "La NASA advierte de mucho tráfico los días de lanzamiento y pide a los visitantes que sigan las indicaciones del personal de seguridad, la policía y emergencias. Nombra Marina Park, Jetty Park, el muelle de Cocoa Beach y Space View Park como lugares públicos para estacionar y mirar.",
 "No official page we could read states which public roads, such as A1A, SR 528 or SR 405, close for a launch, and the Space Force pages did not answer our reader. Plan for traffic and check local news and the county on the day.":
  "Ninguna página oficial que pudimos leer dice qué carreteras públicas, como la A1A, la SR 528 o la SR 405, cierran por un lanzamiento, y las páginas de la Fuerza Espacial no respondieron a nuestro lector. Prevé tráfico y consulta las noticias locales y el condado ese día.",
}
exact = dict(ES)
for r, ns in notes.items():
    for n in ns:
        for k in (n["h"], n["p"]):
            assert k in ES, f"missing Spanish for: {k[:60]}"
(ROOT / "data/es/97-localnotes.json").write_text(json.dumps({"_note": "Local notes (gowatch.local_notes), made by scripts/make_es_localnotes.py.", "exact": exact, "patterns": [["Checked (?P<mesl>Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December) (?P<d>\\d{1,2}), (?P<y>\\d{4})\\.", "Consultado el {d} de {mesl} de {y}."]]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(exact), "texts")
