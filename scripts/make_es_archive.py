#!/usr/bin/env python3
"""Writes data/es/84-archive.json: the Spanish for the archive pages (archive_pages.py). Rocket, pad, location and provider names stay as they
are (listed from the record so each is a known text); orbit codes too. Run again after the record changes."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import archive_pages as ap  # noqa: E402

rows, _ = ap.load(ROOT / "data/history/stats.json", datetime.now(timezone.utc))
MON = "January|February|March|April|May|June|July|August|September|October|November|December"
ES = {m: s for m, s in zip(MON.split("|"), "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}
RES = "Success|Failure|Partial failure"
import launch_pages as lp  # noqa: E402
ap.assign(rows, lp)
exact = {
    "Archive": "Archivo",
    "Date": "Fecha",
    "Rocket": "Cohete",
    "Provider": "Proveedor",
    "Pad": "Plataforma",
    "Location": "Ubicación",
    "Orbit": "Órbita",
    "Launch page": "Página del lanzamiento",
    "Watch the replay": "Ver la repetición",
    "Earlier": "Antes",
    "Later": "Después",
    "No replay link is kept for this launch: Astro Radar keeps webcast links only for the last 7 days of flights.":
        "No se guarda un enlace de repetición de este lanzamiento: Astro Radar conserva los enlaces de transmisión solo de los vuelos de los últimos 7 días.",
    "Result, rocket, provider and pad are from Launch Library 2 (The Space Devs).": "El resultado, el cohete, el proveedor y la plataforma son de Launch Library 2 (The Space Devs).",
    "From Launch Library 2 (The Space Devs).": "De Launch Library 2 (The Space Devs).",
    "The statistics count the same record.": "Las estadísticas cuentan el mismo registro.",
    "Launch archive": "Archivo de lanzamientos",
    "Launch archive · Astro Radar": "Archivo de lanzamientos · Astro Radar",
}
for r in rows:
    for k in ("rocket", "veh", "prov", "pad", "loc", "orbit", "short", "mis"):
        if r.get(k):
            exact.setdefault(r[k], r[k])
M = f"(?P<mesl>{MON})"

patterns = [
    [rf"{M} (?P<y>\d{{4}})", "{mesl} de {y}"],
    [rf"All of {M} (?P<y>\d{{4}})", "Todo {mesl} de {y}"],
    [rf"Launches in {M} (?P<y>\d{{4}})", "Lanzamientos de {mesl} de {y}"],
    [r"(?P<n>\d+) launches · (?P<k>\d+) successful", "{n} lanzamientos · {k} exitosos"],
    [r"(?P<n>\d+) flown launch(?:es)?, (?P<k>\d+) successful\.", "{n} lanzamientos realizados, {k} exitosos."],
    [r"The last 12 months of rocket launches: (?P<n>[\d,]+) flights, one page each\.", "Los últimos 12 meses de lanzamientos de cohetes: {n} vuelos, una página por cada uno."],
    [rf"From Launch Library 2 \(The Space Devs\), the record fetched (?P<d>[\d-]+); launches after that day appear on the next refresh\. The", "De Launch Library 2 (The Space Devs), registro obtenido el {d}; los lanzamientos posteriores a ese día aparecen en la próxima actualización. Las"],
    [r"Every rocket launch of the last 12 months, (?P<n>[\d,]+) flights, by month, with the result, rocket, provider and pad\.", "Todos los lanzamientos de cohetes de los últimos 12 meses, {n} vuelos, por mes, con el resultado, el cohete, el proveedor y la plataforma."],
    [rf"Every rocket launch that flew in {M} (?P<y>\d{{4}}): (?P<n>\d+) launches, (?P<k>\d+) successful, with rocket, provider and result\.", "Todos los lanzamientos de cohetes de {mesl} de {y}: {n} lanzamientos, {k} exitosos, con cohete, proveedor y resultado."],
    [rf"(?P<t>.+?) · {M} (?P<d>\d{{1,2}}), (?P<y>\d{{4}})", "{t} · {d} de {mesl} de {y}"],
    [rf"(?P<t>.+?) · (?P<lres>{RES})", "{t} · {lres}"],
    [rf"(?P<t>.+?) · (?P<lres>{RES}) ·", "{t} · {lres} ·"],
    [rf"(?P<t>.+?): (?P<ro>.+?) launch on {M} (?P<d>\d{{1,2}}), (?P<y>\d{{4}})\. Result: (?P<hres>success|failure|partial failure)\.", "{t}: lanzamiento de {ro} el {d} de {mesl} de {y}. Resultado: {hres}."],
]
expanded = patterns
out = {"_note": "The archive pages (archive_pages.py), made by scripts/make_es_archive.py.", "exact": exact, "patterns": expanded}
(ROOT / "data/es/84-archive.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(exact), "texts", len(expanded), "patterns")
