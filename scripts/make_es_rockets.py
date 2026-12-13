#!/usr/bin/env python3
"""Writes data/es/82-rockets.json: the Spanish for the rocket pages' fixed words, plus each manufacturer and link host as it is
(names stay as they are). Run again after scripts/fetch_rockets.py brings a new manufacturer."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rk = json.loads((ROOT / "data/rockets.json").read_text(encoding="utf-8"))["rockets"]
exact = {
    "Rockets": "Cohetes",
    "Next launches": "Próximos lanzamientos",
    "At a glance": "De un vistazo",
    "Flight record": "Historial de vuelos",
    "Manufacturer": "Fabricante",
    "First flight": "Primer vuelo",
    "Height": "Altura",
    "Diameter": "Diámetro",
    "Stages": "Etapas",
    "Liftoff mass": "Masa al despegue",
    "Liftoff thrust": "Empuje al despegue",
    "To low Earth orbit": "A órbita terrestre baja",
    "To geostationary transfer": "A órbita de transferencia geoestacionaria",
    "Reusable": "Reutilizable",
    "Yes": "Sí",
    "No": "No",
    "Launches": "Lanzamientos",
    "Successful": "Exitosos",
    "Failed": "Fallidos",
    "Still to come": "Por venir",
    "Booster landings": "Aterrizajes del propulsor",
    "More about this rocket": "Más sobre este cohete",
    "Wikipedia": "Wikipedia",
    "All rockets": "Todos los cohetes",
    "The description is Launch Library 2's.": "La descripción es de Launch Library 2.",
    "Flying in the next 30 days.": "Vuelan en los próximos 30 días.",
    "No listed rocket has a launch in the next 30 days.": "Ningún cohete de la lista tiene un lanzamiento en los próximos 30 días.",
    "Specs and flight counts are from Launch Library 2. Launch providers have the rockets they fly.": "Las especificaciones y los conteos de vuelos son de Launch Library 2. Los proveedores de lanzamiento tienen los cohetes que operan.",
    "Rockets · Astro Radar": "Cohetes · Astro Radar",
}
names = {r.get("mf") for r in rk if r.get("mf")}
for n in sorted(names):
    exact.setdefault(n, n)
for r in rk:
    for k in ("info", "wiki"):
        if r.get(k):
            h = r[k].split("/")[2]
            h = h[4:] if h.startswith("www.") else h
            exact.setdefault(h, h)
patterns = [
    [r"(?P<a>[\d.,]+) m \((?P<b>[\d.,]+) ft\)", "{a} m ({b} pies)"],
    [r"(?P<a>[\d,]+) kg \((?P<b>[\d,]+) lb\)", "{a} kg ({b} lb)"],
    [r"(?P<a>[\d,]+) kN", "{a} kN"],
    [r"(?P<a>[\d,]+) t", "{a} t"],
    [r"(?P<a>[\d,]+) of (?P<b>[\d,]+)", "{a} de {b}"],
    [r"Every other rocket \((?P<n>\d+)\)", "Todos los demás cohetes ({n})"],
    [r"No (?P<n>.+?) launches are listed in the next 30 days right now\.", "Ahora no hay lanzamientos de {n} en los próximos 30 días."],
    [r"Specs and flight counts are from Launch Library 2 \(The Space Devs\), fetched (?P<d>[\d-]+); counts change after every launch\. Launch times and status are as of",
     "Las especificaciones y los conteos de vuelos son de Launch Library 2 (The Space Devs), obtenidos el {d}; los conteos cambian con cada lanzamiento. Los horarios y el estado de los lanzamientos son de"],
    [r"(?P<n>.+?): height, liftoff mass, payload, flight record and its (?P<c>\d+) launch(?:es)? in the next 30 days\.", "{n}: altura, masa al despegue, carga útil, historial de vuelos y sus {c} lanzamientos en los próximos 30 días."],
    [r"(?P<n>.+?): height, liftoff mass, payload and flight record, from Launch Library 2\.", "{n}: altura, masa al despegue, carga útil e historial de vuelos, de Launch Library 2."],
]
patterns.append([r"About (?P<n>.+)", "Sobre {n}"])
exact["Specs and flight counts are from Launch Library 2."] = "Las especificaciones y los conteos de vuelos son de Launch Library 2."
exact["have the rockets they fly."] = "tienen los cohetes que operan."
for r in rk:  # rocket names (and their full names) stay as they are
    for n in (r["name"], r.get("full")):
        if n:
            exact.setdefault(n, n)
exact[". Astro Radar is independent and is not affiliated with or endorsed by any rocket maker or launch provider."] = ". Astro Radar es independiente y no está afiliado a ningún fabricante de cohetes ni proveedor de lanzamientos, ni cuenta con su respaldo."
exact["Every active rocket on Astro Radar with its height, payload and flight record, and the ones launching in the next 30 days."] = "Todos los cohetes activos en Astro Radar con su altura, carga útil e historial de vuelos, y los que despegan en los próximos 30 días."
out = {"_note": "Rocket pages (rocket_pages.py). Made by scripts/make_es_rockets.py.", "exact": exact, "patterns": patterns}
(ROOT / "data/es/82-rockets.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(exact), "texts")
