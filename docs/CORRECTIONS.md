# Corrections: how the list is kept (Phase 16 A6)

The page `/corrections/` has two parts. This file is the rule for the second, the hand kept list in `data/corrections.json`.

1. **Launch times that moved** is built, never written: `corrections_page._moves` counts the slips and scrubs in `changes.json` (the change log
   `scripts/changelog.py` makes at every feed fetch, 45 days). Only the 12 newest are listed, and only for launches the feed still names.
2. **Corrections to our estimates** is the list below. An entry is added when a sighting, an independent review or a bug shows that something the site
   said about a view, a time or a number was wrong, and the model or the page was changed because of it. It is added in the same pull request as the
   fix, the test and the row in `docs/VISIBILITY.md` (for the visibility model). Entries are never deleted or softened afterwards; a later change gets
   its own entry.

## An entry

```json
{"date": "2026-12-04", "title": "SLS seen in daylight",
 "was": "What the site said, and how it was wrong, in one or two plain sentences.",
 "now": "What it says now, and the limit that still holds.",
 "es": {"title": "...", "was": "...", "now": "..."}}
```

Rules: newest first; the date is the day the fix shipped (YYYY-MM-DD); plain words, no hyphens in the copy (a visitor reads it), no blame, no
number the repository does not hold (every figure comes from `docs/VISIBILITY.md` or the test that checks it); give the Spanish in `es` by hand,
then run `python scripts/make_es_corrections.py` (it writes `data/es/95-corrections.json`) and `python -m unittest tests.test_corrections_page`.

## What is not a correction

A launch that slipped (that is the first part), a typo, a layout fix, a new feature, or a number that changed because Launch Library's data changed.
A wrong provider fact, link or place we published is a correction: say what the page said and what it says now.

## Reporting one

The page links the project's GitHub issues. A report is read, checked against an official page or the model's tests, and either fixed (and listed here)
or answered.
