#!/usr/bin/env python3
"""The Space Coast flyer: a printable US letter PDF (assets/flyer/astro-radar-space-coast.pdf) for viewing spots and the Kennedy Space Center.

    pip install qrcode
    python3 scripts/make_flyer.py [--feed dist/launches.json] [--now ISO] [--chrome PATH] [--html-only]

What is on it: the headline, three steps, a QR code to https://astroradar.io/ksc/ (the address already printed elsewhere, which sends people to the
Space Coast guide), the next Florida launches from the feed with the day and the pad's own time and zone (a sheet of paper cannot know its reader,
so never UTC), the site and the independence line. Dark ink on white (it is printed), set in Barlow (the site's own font files, SIL Open Font
License); the QR code is an inline SVG, so it prints sharp at any size. Only names and times from the feed are printed; the page says "as of" the
day it was made and that times change, and sends people to the QR for the live ones. No hyphens in copy.

Chrome (headless) prints the HTML: `--chrome` or the CHROME environment variable, else the usual places. The PDF is committed (about 100 KB), so
the build needs neither Chrome nor qrcode; make it again when the launches it lists are old. `--html-only` writes the page next to the PDF."""
import argparse
import base64
import html
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "assets" / "flyer" / "astro-radar-space-coast.pdf"
URL = "https://astroradar.io/ksc/"
SITE = "https://astroradar.io/"
FONTS = (("Barlow", 400, "barlow-400"), ("Barlow", 500, "barlow-500"), ("Barlow", 600, "barlow-600"), ("Barlow Condensed", 600, "barlow-condensed-600"))
CHROMES = ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
           "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
e = html.escape


def qr_svg():
    import qrcode
    q = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=0)
    q.add_data(URL)
    q.make(fit=True)
    m = q.get_matrix()
    n = len(m)
    path = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(m) for x, on in enumerate(row) if on)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {n + 8} {n + 8}" shape-rendering="crispEdges" role="img" '
            f'aria-label="QR code for astroradar.io/ksc"><rect x="-4" y="-4" width="{n + 8}" height="{n + 8}" fill="#fff"/><path d="{path}" fill="#03050B"/></svg>')


def feed_of(path):
    if path:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    with urllib.request.urlopen(urllib.request.Request(SITE + "launches.json", headers={"User-Agent": "astro-radar-flyer"}), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def next_florida(feed, now, n=4):
    import launch_pages as lp
    out = []
    for f in sorted(feed.get("launches") or [], key=lambda f: str(f.get("utc"))):
        try:
            when = datetime.fromisoformat(str(f["utc"]).replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        if (f.get("pad") or {}).get("st") != "FL" or when < now or f.get("st") == "flight" or not f.get("mis") or not f.get("veh"):
            continue
        out.append((lp.short_name(f["mis"], f["veh"]), f["veh"], lp.pad_when(when, f.get("tz"), at=""), f.get("st") == "tbd"))
        if len(out) >= n:
            break
    return out


def font_css():
    css = ""
    for fam, w, f in FONTS:
        b = base64.b64encode((ROOT / "assets" / "fonts" / (f + ".woff2")).read_bytes()).decode()
        css += f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{b}) format("woff2")}}\n'
    return css


def page(feed, now):
    rows = next_florida(feed, now)
    li = "".join(f'<li><b>{e(name)}</b><span>{e(veh)} · {e(when)}{" · time to be confirmed" if tbc else ""}</span></li>' for name, veh, when, tbc in rows)
    nxt = (f'<h2>Next from Florida</h2><ul>{li}</ul><p class="note">As of {now:%B} {now.day}, {now.year}. Launch times change: scan the code for the live ones.</p>'
           if rows else '<p class="note">Scan the code for the next launches from Florida.</p>')
    mark = (ROOT / "assets" / "astro-mark.svg").read_text(encoding="utf-8")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Astro Radar: watch a launch from the Space Coast</title>
<style>{font_css()}
@page{{size:8.5in 11in;margin:0}}
*{{box-sizing:border-box}}html,body{{margin:0;background:#fff;color:#03050B;font-family:Barlow,Arial,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.sheet{{width:8.5in;height:11in;padding:.6in .75in;overflow:hidden;display:flex;flex-direction:column}}
.brand{{display:flex;align-items:center;gap:12px;font:600 22px "Barlow Condensed";letter-spacing:.18em;text-transform:uppercase}}
.brand svg{{width:54px;height:54px;background:#03050B;border-radius:12px;padding:7px}}
h1{{font:600 58px/1 "Barlow Condensed";text-transform:uppercase;margin:.34in 0 .14in;letter-spacing:.01em}}
.lead{{font:500 22px/1.3 Barlow;max-width:6.2in;margin:0}}
.mid{{display:flex;gap:.5in;align-items:center;margin:.26in 0 .18in}}
.qr{{width:2.8in;height:2.8in;flex:none;border:2px solid #03050B}}
.steps{{margin:0;padding:0;list-style:none;counter-reset:s;display:grid;gap:.2in}}
.steps li{{counter-increment:s;font:500 22px/1.3 Barlow;padding-left:.5in;position:relative}}
.steps li::before{{content:counter(s);position:absolute;left:0;top:-2px;width:.36in;height:.36in;border-radius:50%;background:#03050B;color:#fff;font:600 20px/.36in Barlow;text-align:center}}
h2{{font:600 30px "Barlow Condensed";text-transform:uppercase;letter-spacing:.04em;margin:.1in 0 .1in}}
ul{{list-style:none;margin:0;padding:0}}
.next li{{display:flex;justify-content:space-between;gap:.3in;border-top:1px solid #9aa3b8;padding:.09in 0;font:500 21px/1.25 Barlow}}
.next li b{{font-weight:600}}.next li span{{text-align:right;color:#27304a}}
.note{{font:400 17px/1.4 Barlow;color:#27304a;margin:.12in 0 0}}
.foot{{margin-top:auto;border-top:2px solid #03050B;padding-top:.14in;display:flex;justify-content:space-between;gap:.4in;font:400 15px/1.4 Barlow;color:#27304a}}
.foot b{{font:600 24px "Barlow";color:#03050B}}
</style></head><body><div class="sheet">
<div class="brand">{mark}<span>Astro Radar</span></div>
<h1>Watch the launch. Know where to look.</h1>
<p class="lead">A free launch tracker that says whether you can see a launch from where you stand, which way to look and how high.</p>
<div class="mid"><div class="qr">{qr_svg()}</div>
<ol class="steps"><li>Scan the code, or go to astroradar.io</li><li>Type your ZIP code. It stays in your browser.</li><li>See the countdown, the official stream and where to look.</li></ol></div>
<div class="next">{nxt}</div>
<div class="foot"><div><b>astroradar.io</b><br>Free. No ads. No account needed.</div>
<div style="max-width:3.6in;text-align:right">Astro Radar is independent and is not affiliated with any launch provider or space agency. A modeled estimate, never a promise. Launch data from Launch Library 2.</div></div>
</div></body></html>"""


def chrome_path(arg):
    for c in (arg, os.environ.get("CHROME"), *CHROMES, shutil.which("google-chrome"), shutil.which("chromium")):
        if c and pathlib.Path(c).exists():
            return c
    raise SystemExit("no Chrome found: pass --chrome PATH or set CHROME")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed")
    ap.add_argument("--now")
    ap.add_argument("--chrome")
    ap.add_argument("--html-only", action="store_true")
    a = ap.parse_args()
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    h = page(feed_of(a.feed), now)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if a.html_only:
        OUT.with_suffix(".html").write_text(h, encoding="utf-8")
        print("wrote", OUT.with_suffix(".html"))
        return
    with tempfile.TemporaryDirectory() as d:
        src = pathlib.Path(d) / "flyer.html"
        src.write_text(h, encoding="utf-8")
        subprocess.run([chrome_path(a.chrome), "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT}", src.as_uri()],
                       check=True, capture_output=True, timeout=120)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
