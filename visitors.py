"""Space Coast visitors (Phase 7 M8): on the region guides, (a) launch day traffic and parking tips from official pages, each with its source and
the day it was read; (b) one map of every sourced viewing place, an inline SVG with OpenStreetMap links beside it; (c) where to eat and stay near the
Space Coast pads, a plain list (name, town, what its own site says, its official site, the day read), no paid placements and no ratings.
The words come only from data/visitors.json, written by hand from pages we read; the places for the map come from data/viewing_spots.json.
Nothing is estimated. No hyphens in copy."""
import html
import json
import math
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
e = html.escape
_DATA = None


def data():
    global _DATA
    if _DATA is None:
        p = HERE / "data" / "visitors.json"
        _DATA = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"traffic": [], "stay": [], "eat": []}
    return _DATA


def _day(d):
    try:
        x = datetime.strptime(d, "%Y-%m-%d")
        return f"{x:%b} {x.day}, {x.year}"
    except (TypeError, ValueError):
        return str(d)


def _title(t):
    return re.sub(r"\s+-\s+", ", ", str(t))


def traffic_html(region):
    """launch day traffic and parking tips for a region, folded, each tip with its source and the day it was read; "" when there are none"""
    tips = [t for t in data().get("traffic") or [] if t.get("region") == region]
    if not tips:
        return ""
    li = "".join(f'<li>{e(t["tip"])} <span class="vsrc">Source: <a href="{e(t["source"])}" target="_blank" rel="noopener">{e(_title(t["title"]))}</a>, '
                 f'read {e(_day(t.get("read")))}.</span></li>' for t in tips)
    return ('<details class="fold"><summary><h2>Launch day traffic and parking</h2></summary>'
            f'<ul class="vtips">{li}</ul><p class="muted">Only what the official pages above say, in our words. Closures change launch by launch: check '
            "the source on the day.</p></details>")


def _line(x):
    return (f'<li><span class="t"><a href="{e(x["website"])}" target="_blank" rel="noopener">{e(x["name"])}</a>'
            f'<span>{e(x["town"])} · {e(x["what"])}</span><span>Read {e(_day(x.get("read")))}</span></span></li>')


def eat_stay_html(region):
    """where to eat and stay: only for the Space Coast, a plain list from each place's own website; "" for other regions"""
    d = data()
    if region != "cape" or not (d.get("stay") or d.get("eat")):
        return ""
    out = ""
    if d.get("stay"):
        out += "<h3>Stay</h3><ul class=\"ul\">" + "".join(_line(x) for x in d["stay"]) + "</ul>"
    if d.get("eat"):
        out += "<h3>Eat</h3><ul class=\"ul\">" + "".join(_line(x) for x in d["eat"]) + "</ul>"
    return ('<details class="fold"><summary><h2>Where to eat and stay</h2></summary>' + out +
            '<p class="muted">A short list, not a complete or ranked one: each place is here because its own website says what it is, and none paid '
            "to be listed. We copy no ratings or reviews. Check hours and availability with the place.</p></details>")


def map_svg(places, pad, region):
    """an inline SVG of the pad and each viewing place, numbered as the list below the map is ([(km, place)] nearest first); None under two places.
    A flat map (a dot nudged a little when two would overlap): east to the right, north up, east west stretched by the cosine of the latitude, so the distances look right."""
    if len(places) < 2:
        return None
    lat0, lon0 = pad[0], pad[1]
    k = math.cos(math.radians(lat0))
    pts = [((p["lon"] - lon0) * k, p["lat"] - lat0) for _, p in places] + [(0.0, 0.0)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    W, H = 360, 300
    pad_px = 26
    s = min((W - 2 * pad_px) / max(max(xs) - min(xs), 0.02), (H - 2 * pad_px) / max(max(ys) - min(ys), 0.02))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def at(x, y):
        return round(W / 2 + (x - cx) * s, 1), round(H / 2 - (y - cy) * s, 1)

    px, py = at(0, 0)
    g = [f'<path class="vpad" d="M{px} {py - 9}l9 9l-9 9l-9 -9z"/><text class="vl" x="{px + 14}" y="{py + 5}">Pad</text>']
    placed = []
    for i, (_, p) in enumerate(places, 1):
        x, y = at((p["lon"] - lon0) * k, p["lat"] - lat0)
        n = 0
        while any(math.hypot(x - a, y - b) < 27 for a, b in placed) and n < 40:  # nudge a dot off one it would cover, in a widening spiral
            n += 1
            x0, y0 = at((p["lon"] - lon0) * k, p["lat"] - lat0)
            x, y = round(x0 + 16 * math.sqrt(n) * math.cos(n * 2.4), 1), round(y0 + 16 * math.sqrt(n) * math.sin(n * 2.4), 1)
        placed.append((x, y))
        g.append(f'<circle class="vdot" cx="{x}" cy="{y}" r="12"/><text class="vn" x="{x}" y="{y + 5}" text-anchor="middle">{i}</text>')
    return (f'<svg class="vmap" viewBox="0 0 {W} {H}" role="img" aria-label="Map of the viewing places on this page around the launch pad, numbered as the list below it">'
            f'<rect class="vbg" width="{W}" height="{H}" rx="14"/>' + "".join(g) + "</svg>")
