#!/usr/bin/env python3
"""Writes data/es/95-corrections.json from data/corrections.json: the hand kept Spanish of each correction (its `es` block) and the page's own sentences.
Run after adding or changing an entry."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ents = json.loads((ROOT / "data/corrections.json").read_text(encoding="utf-8"))["entries"]
exact = {
    "Corrections": "Correcciones",
    "When Astro Radar was wrong and changed, and how often launch times move. Nothing here is hidden: a fix is added, never removed.":
        "Cuándo Astro Radar se equivocó y lo cambió, y con qué frecuencia se mueven las horas de lanzamiento. Aquí no se oculta nada: una corrección se añade, nunca se quita.",
    "Launch times that moved": "Horas de lanzamiento que cambiaron",
    "This build has no change log, so no count is shown.": "Esta versión no tiene registro de cambios, así que no se muestra ningún conteo.",
    "Astro Radar saw no launch time move in the last 45 days of its change log.": "Astro Radar no vio mover ninguna hora de lanzamiento en los últimos 45 días de su registro de cambios.",
    "Astro Radar checks Launch Library every 30 minutes, so a move that came and went between two checks is not counted, and a move is only as exact as the minute it was seen. Times are in your time zone.":
        "Astro Radar consulta Launch Library cada 30 minutos, así que un cambio que fue y volvió entre dos consultas no se cuenta, y un cambio solo es tan exacto como el minuto en que se vio. Las horas están en tu zona horaria.",
    "Corrections to our estimates": "Correcciones a nuestras estimaciones",
    "The Look Up verdict is a modeled estimate from the flight path and the sun, and it can be wrong. When a sighting or a review shows it was, we change the model, its test and this list together. Newest first.":
        "El veredicto de Mira arriba es una estimación modelada a partir de la trayectoria de vuelo y el sol, y puede equivocarse. Cuando un avistamiento o una revisión lo muestra, cambiamos el modelo, su prueba y esta lista a la vez. Lo más reciente primero.",
    "What was wrong.": "Qué estaba mal.",
    "What it says now.": "Qué dice ahora.",
    "How the view is estimated": "Cómo se estima la vista",
    "Report a mistake": "Informar de un error",
    "Launch times that moved in the last 45 days, and the corrections Astro Radar made to its own visibility estimates, with what was wrong and what it says now.":
        "Horas de lanzamiento que cambiaron en los últimos 45 días, y las correcciones que Astro Radar hizo a sus propias estimaciones de visibilidad, con lo que estaba mal y lo que dice ahora.",
}
for c in ents:
    es = c["es"]
    exact[c["title"]] = es["title"]
    exact[c["was"]] = es["was"]
    exact[c["now"]] = es["now"]
pats = [
    ["In the last 45 days Astro Radar saw (?P<m>\\d+) moves? of a launch time \\((?P<s>\\d+) of them (?:a scrub|scrubs)\\), across (?P<l>\\d+) (?:launch|launches)\\. The newest are below, each with the launch's own page\\.",
     "En los últimos 45 días Astro Radar vio {m} cambios en la hora de un lanzamiento ({s} de ellos cancelaciones), en {l} lanzamientos. Los más recientes están abajo, cada uno con la página del lanzamiento."],
]
out = {"_note": "Corrections page (corrections_page.py), made by scripts/make_es_corrections.py from data/corrections.json.", "exact": exact, "patterns": pats}
(ROOT / "data/es/95-corrections.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(exact), "texts")
