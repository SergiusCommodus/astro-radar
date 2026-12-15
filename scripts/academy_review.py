#!/usr/bin/env python3
"""Lists the Academy lessons whose facts were last checked more than 180 days ago into docs/ACADEMY_REVIEW.md (Phase 16 C4).

  python3 scripts/academy_review.py            write docs/ACADEMY_REVIEW.md as of today
  python3 scripts/academy_review.py --today 2027-07-01 --out /tmp/x.md
A lesson is checked again by reading its Sources pages (the list under it on its page), updating the lesson and the course's docs/research_<topic>.json (its
`read` day), then running this again."""
import argparse
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import academy_fresh as F  # noqa: E402


def render(today):
    rows = F.due(today)
    head = (f"# Academy lessons to check again\n\nAs of {today:%B} {today.day}, {today.year}. A lesson is listed when its facts were last checked more than {F.STALE_DAYS} days ago "
            "(the `read` day of the course's research record, or the day in `academy_lessons.CHECKED` for a course with no record of its own).\n\n"
            "To check one again: open the pages under Sources on the lesson, read them, change the lesson where a page now says something else, set the `read` day in the research "
            "record, then run `python3 scripts/academy_review.py`.\n\n")
    if not rows:
        return head + "Nothing is due. Every lesson was checked within the last 180 days.\n"
    t = "| Lesson | Course | Checked | Days ago | Record |\n|---|---|---|---|---|\n"
    t += "".join(f"| [{title}](https://astroradar.io/academy/{slug}/) | {c} | {d:%Y-%m-%d} | {age} | `{src}` |\n" for slug, title, c, d, age, src in rows)
    return head + f"{len(rows)} lessons due.\n\n" + t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", help="YYYY-MM-DD (default today)")
    ap.add_argument("--out", default=str(ROOT / "docs" / "ACADEMY_REVIEW.md"))
    a = ap.parse_args()
    today = datetime.strptime(a.today, "%Y-%m-%d").date() if a.today else date.today()
    Path(a.out).write_text(render(today), encoding="utf-8")
    print(f"{len(F.due(today))} lessons due, written to {a.out}")
