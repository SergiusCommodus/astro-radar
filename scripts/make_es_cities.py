#!/usr/bin/env python3
"""Writes data/es/83-cities.json: the Spanish for the city pages' words added with the 20 new cities. City names stay as they are (an
entry that maps a name to itself is left out of es.js, es_site.run_time); the headings and sentences are translated whole."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cs = json.loads((ROOT / "data/cities.json").read_text(encoding="utf-8"))["cities"]
exact = {
    "Other cities near the same coast:": "Otras ciudades de la misma costa:",
    "Every city": "Todas las ciudades",
    "Watch from Starbase": "Míralo desde Starbase",
    "Florida, Georgia and the Carolinas": "Florida, Georgia y las Carolinas",
    "California and Arizona": "California y Arizona",
    "Texas": "Texas",
    "Cities near the three busiest launch coasts, each with the launches it can see and which way to look.":
        "Ciudades cerca de las tres costas de lanzamiento más activas, cada una con los lanzamientos que puede ver y hacia dónde mirar.",
    "Which rocket launches you can see from cities in Florida, Georgia, the Carolinas, California, Arizona and Texas, and which way to look.":
        "Qué lanzamientos de cohetes puedes ver desde ciudades de Florida, Georgia, las Carolinas, California, Arizona y Texas, y hacia dónde mirar.",
    ": cities in Florida, Georgia, the Carolinas, California, Arizona and Texas, with the launches each can see and which way to look.":
        ": ciudades de Florida, Georgia, las Carolinas, California, Arizona y Texas, con los lanzamientos que cada una puede ver y hacia dónde mirar.",
}
for c in cs:
    exact.setdefault(c["name"], c["name"])
    exact.setdefault(f'{c["name"]}, {c["st"]}', f'{c["name"]}, {c["st"]}')
out = {"_note": "City pages (cities.py), made by scripts/make_es_cities.py.", "exact": exact, "patterns": []}
(ROOT / "data/es/83-cities.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(exact), "texts")
