"""Lesson freshness (Phase 16 C4, scripts/academy_review.py, docs/ACADEMY_REVIEW.md, tests/test_academy_fresh.py): the day a course's facts were checked.

A lesson page says when its facts were checked. That day is the `read` (or `checked`) day of the course's research record, docs/research_<topic>.json, which a
research agent wrote on the day it read the pages; a course with no record of its own keeps the day written in academy_lessons.CHECKED. `STALE_DAYS` after
that day the lesson goes on the review list (docs/ACADEMY_REVIEW.md) so its pages get read again."""
import json
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STALE_DAYS = 180
# course slug (academy_pages.TOPICS) -> docs/research_<name>.json; a course not here has no record of its own
RESEARCH = {
    "howrockets": "rockets_how", "history": "rockets_history", "spacex": "spacex", "mars": "mars", "scopes": "telescopes", "careers": "careers", "watch": "watching",
    "orbits": "orbits", "weather": "weather", "iss": "iss", "sats": "sats", "sites": "sites", "countdown": "countdown", "moon": "moon", "stations": "stations",
    "astronaut": "astronaut", "comets": "comets", "agencies": "agencies", "skywatch": "skywatch", "eclipses": "eclipses", "spacewalks": "spacewalks", "engines": "engines", "debris": "debris", "issparts": "issparts", "eyes": "eyes", "landings": "landings", "jwst": "jwst", "sun": "sun", "blackholes": "blackholes", "rovers": "rovers", "pioneers": "pioneers", "fuels": "fuels", "transfer": "transfer", "lifesupport": "lifesupport", "exoworlds": "exoworlds",
"exoworlds": "exoworlds", "marsmissions": "marsmissions",
}


def _day(s):
    return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()


def default_day():
    import academy_lessons
    return datetime.strptime(academy_lessons.CHECKED, "%B %d, %Y").date()


def checked_on(course):
    """(the day the course's facts were checked, the file it comes from)"""
    name = RESEARCH.get(course)
    if name:
        p = HERE / "docs" / f"research_{name}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            v = d.get("read") or d.get("checked")
            if v:
                return _day(v), f"docs/research_{name}.json"
    return default_day(), "academy_lessons.CHECKED"


def text(course):
    """the day as a lesson page says it: December 14, 2026"""
    d = checked_on(course)[0]
    return f"{d:%B} {d.day}, {d.year}"


def due(today=None):
    """lessons whose facts were checked more than STALE_DAYS ago: [(slug, title, course, day, age, source file)], oldest first"""
    import academy_lessons
    today = today or date.today()
    out = []
    for l in academy_lessons.ALL:
        c = academy_lessons.topic_key(l["slug"])
        d, src = checked_on(c)
        age = (today - d).days
        if age > STALE_DAYS:
            out.append((l["slug"], l["title"], c, d, age, src))
    return sorted(out, key=lambda x: -x[4])
