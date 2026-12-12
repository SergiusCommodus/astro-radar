#!/usr/bin/env python3
"""The weekly error summary (Phase 8 M2): asks the Worker's error log for the last 7 days and prints a short Markdown report.

    ERRORS_URL=https://<the Worker> ERRORS_KEY=... python3 scripts/errors_summary.py [--days 7] [--file summary.json]

Exit code 0: no errors, or the log is not set up (said on stderr); 10: there were errors (the report is on stdout, for the workflow to open an
issue with); 1: the log could not be read. Standard library only. `--file` reads a saved answer instead (tests). The key is never printed."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone


def fetch(base, key, days):
    req = urllib.request.Request(f"{base.rstrip('/')}/errors/summary?days={days}", headers={"Authorization": "Bearer " + key, "User-Agent": "astro-radar-errors-summary"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def when(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%b %d %H:%M UTC") if ms else "?"


def report(s):
    """Markdown for one summary answer: totals, then each error, most often first, with where it happened"""
    lines = [f"Script errors reported by the site in the last {s.get('days', 7)} days (since {s.get('since')}): **{s.get('total', 0)}** in all."]
    if s.get("dropped"):
        lines.append(f"{s['dropped']} more were dropped by the rate limits.")
    if not s.get("errors"):
        lines.append("\nNo errors.")
        return "\n".join(lines)
    lines += ["", "| Times | Error | Script | Page | Browser | Last seen |", "|---|---|---|---|---|---|"]
    for g in s["errors"]:
        cell = lambda t: str(t or "").replace("|", "/").replace("\n", " ")
        where = cell(g.get("src")) + (f":{g.get('line')}:{g.get('col')}" if g.get("line") else "")
        lines.append(f"| {g.get('n')} | {cell(g.get('msg'))} | {where} | {cell(g.get('page'))} | {cell(g.get('browser'))} | {when(g.get('last'))} |")
    lines.append("\nMessages have addresses cut to paths and emails and ZIP codes hidden. What to do: docs/ERRORS-SETUP.md.")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--file")
    a = ap.parse_args(argv)
    if a.file:
        s = json.load(open(a.file, encoding="utf-8"))
    else:
        base, key = os.environ.get("ERRORS_URL", ""), os.environ.get("ERRORS_KEY", "")
        if not base or not key:
            print("The error log is not set up (ERRORS_URL or ERRORS_KEY is empty): nothing to summarize.", file=sys.stderr)
            return 0
        try:
            s = fetch(base, key, a.days)
        except (urllib.error.URLError, ValueError, OSError) as e:
            print(f"could not read the error log: {type(e).__name__}", file=sys.stderr)
            return 1
    print(report(s))
    return 10 if s.get("total") else 0


if __name__ == "__main__":
    sys.exit(main())
