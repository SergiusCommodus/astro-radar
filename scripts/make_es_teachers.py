#!/usr/bin/env python3
"""Writes data/es/99-teachers.json: the Spanish of /teachers/ (Phase 16 C3). The fixed sentences are below; each course's title and description are made from
the course title's Spanish already in data/es (the Academy's). Run after build.py has written dist/ (it reads the course titles from teachers_page)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import teachers_page as TP  # noqa: E402

es = {}
for f in sorted((ROOT / "data/es").glob("*.json")):
    if f.name.startswith("99-teachers"):
        continue
    d = json.loads(f.read_text(encoding="utf-8"))
    for sec in ("exact", "static"):
        es.update(d.get(sec) or {})
FIX = {
 "For teachers": "Para docentes",
 "Free space courses you can print: each course has a lesson sheet, the quick checks and an answer key. Not matched to any school standard.": "Cursos gratuitos del espacio para imprimir: cada curso tiene una hoja de lecciones, las comprobaciones rápidas y una clave de respuestas. No están alineados con ningún estándar escolar.",
 "Free courses you can print. Each sheet has the lessons, the quick checks with blank answers and the answer key on its own page.": "Cursos gratuitos que puedes imprimir. Cada hoja tiene las lecciones, las comprobaciones rápidas con las respuestas en blanco y la clave de respuestas en su propia página.",
 "Courses, shortest first": "Cursos, del más corto al más largo",
 "Printable sheet and answer key": "Hoja para imprimir y clave de respuestas",
 "The course": "El curso",
 "Share a course": "Compartir un curso",
 "Every course has its own address, so you can send the one you want: open it and copy the address from your browser, or press Share on a lesson page. The address of this page is astroradar.io/teachers/ and a course page looks like astroradar.io/academy/course/launch/.": "Cada curso tiene su propia dirección, así que puedes enviar el que quieras: ábrelo y copia la dirección de tu navegador, o pulsa Compartir en una página de lección. La dirección de esta página es astroradar.io/teachers/ y una página de curso se ve como astroradar.io/academy/course/launch/.",
 "What these are not": "Lo que esto no es",
 "The courses are not matched to any school standard, and we do not say they meet one. They are short readings with a quick check, written in our own words from NASA, ESA and provider pages that each lesson lists with the day it was checked.": "Los cursos no están alineados con ningún estándar escolar y no decimos que cumplan alguno. Son lecturas cortas con una comprobación rápida, escritas con nuestras palabras a partir de páginas de la NASA, la ESA y los proveedores que cada lección enumera con el día en que se comprobaron.",
 "Nothing here is saved or sent. Lesson progress and certificates stay in the learner's own browser.": "Aquí no se guarda ni se envía nada. El progreso de las lecciones y los certificados se quedan en el navegador de quien aprende.",
 "Print this page. The quick checks start on a new page and the answer key is on its own page after them. Not matched to any school standard.": "Imprime esta página. Las comprobaciones rápidas empiezan en una página nueva y la clave de respuestas está en su propia página después. No está alineada con ningún estándar escolar.",
 "All courses": "Todos los cursos",
 "Quick checks": "Comprobaciones rápidas",
 "Circle one answer for each question.": "Encierra en un círculo una respuesta por pregunta.",
 "Answer key": "Clave de respuestas",
 "Sources, checked December 11, 2026": "Fuentes, comprobadas el 11 de diciembre de 2026",
 "For teachers: printable sheets and answer keys": "Para docentes: hojas para imprimir y claves de respuestas",
}
for s, t, b, ls, m, code, level in TP._courses():
    ts = es.get(t)
    if not ts:
        print("no Spanish title for", t)
        continue
    FIX[f"{t}: lesson sheet and answer key"] = f"{ts}: hoja de lecciones y clave de respuestas"
    FIX[f"A printable sheet for the course {t}: the lessons, the quick checks and the answer key. Not matched to any school standard."] = f"Una hoja para imprimir del curso {ts}: las lecciones, las comprobaciones rápidas y la clave de respuestas. No está alineada con ningún estándar escolar."
(ROOT / "data/es/99-teachers.json").write_text(json.dumps({"_note": "For teachers (teachers_page.py), made by scripts/make_es_teachers.py", "exact": FIX, "patterns": []}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(FIX), "texts")
