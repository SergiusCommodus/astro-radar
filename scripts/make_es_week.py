#!/usr/bin/env python3
"""Writes data/es/85-week.json: the Spanish for /week/ (week_pages.py). The sentences are made from counts, so each count form (one, many)
and each mix of results is its own pattern."""
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
exact = {
    "This week": "Esta semana",
    "This week in launches": "Lanzamientos de esta semana",
    "Flown in the last 7 days": "Realizados en los últimos 7 días",
    "Next 7 days": "Próximos 7 días",
    "Replays": "Repeticiones",
    "No launch in the feed flew in the last 7 days.": "Ningún lanzamiento de la lista voló en los últimos 7 días.",
    "No launch is listed in the next 7 days.": "No hay lanzamientos en la lista para los próximos 7 días.",
    "All upcoming launches": "Todos los próximos lanzamientos",
    "Archive of the last 12 months": "Archivo de los últimos 12 meses",
    "Statistics": "Estadísticas",
    "Webcast": "Transmisión",
    ". The page is rebuilt with every update of the feed and counts only what the feed lists.": ". La página se reconstruye con cada actualización de la lista y cuenta solo lo que la lista incluye.",
    "Launch times, status and results from Launch Library 2 (The Space Devs), as of": "Horarios, estado y resultados de los lanzamientos de Launch Library 2 (The Space Devs), actualizados al",
}
patterns = [[r"By provider: (?P<r>.+)\.", "Por proveedor: {r}."]]
ONE, MANY = r"1", r"(?P<n>(?!1\b)\d+)"
for one in (True, False):
    head = ("1 launch flew" if one else rf"{MANY} launches flew") + " in the last 7 days"
    es_head = "1 lanzamiento realizado" if one else "{n} lanzamientos realizados"
    kinds = (("a", r"(?P<a>\d+) succeeded", "{a} exitosos"), ("b", r"(?P<b>\d+) partly failed", "{b} con falla parcial"), ("c", r"(?P<c>\d+) failed", "{c} fallidos"))
    for k in range(0, 4):
        for sub in itertools.combinations(kinds, k):
            pat = head + (": " + ", ".join(s[1] for s in sub) if sub else "") + r"\."
            tpl = es_head + " en los últimos 7 días" + (": " + ", ".join(s[2] for s in sub) if sub else "") + "."
            patterns.append([pat, tpl])
    pat = ("1 launch is" if one else rf"{MANY} launches are") + r" listed in the next 7 days\."
    patterns.append([pat, ("1 lanzamiento en la lista para los próximos 7 días." if one else "{n} lanzamientos en la lista para los próximos 7 días.")])
for a1 in (True, False):
    for b1 in (True, False):
        pa = "1 rocket launch" if a1 else r"(?P<a>(?!1\b)\d+) rocket launches"
        pb = "1 launch" if b1 else r"(?P<b>(?!1\b)\d+) launches"
        ta = "1 lanzamiento de cohete" if a1 else "{a} lanzamientos de cohetes"
        tb = "1 lanzamiento" if b1 else "{b} lanzamientos"
        patterns.append([rf"{pa} in the last 7 days and {pb} in the next 7, with results, replays and times\.",
                         f"{ta} en los últimos 7 días y {tb} en los próximos 7, con resultados, repeticiones y horarios."])
out = {"_note": "This week in launches (week_pages.py), made by scripts/make_es_week.py.", "exact": exact, "patterns": patterns}
(ROOT / "data/es/85-week.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(exact), "texts", len(patterns), "patterns")
