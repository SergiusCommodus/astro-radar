"""Opt in sightings (Phase 3 M5, docs/SIGHTINGS-SETUP.md): "Send this sighting to Astro Radar to improve Look Up" on the I saw it form.

Off unless data/config.json has "sightings": {"on": true, "url": "https://<the Worker>"} or the build has SIGHTINGS=on (SIGHTINGS_URL
overrides the address). Off, the build writes no checkbox hook, no new origin in any policy and the Privacy page says nothing of it, so the
site is exactly what it was. On, each launch page's I saw it section carries the Worker's address (data-sight) and its policy may reach it.
What is sent, and only when the box is ticked: the launch id, a five digit ZIP code and what was seen. The note is never sent."""
import os
import re

ON = None  # {"url", "origin"} while a build with sightings on writes its pages


class SightingsConfigError(ValueError):
    pass


def load(cfg, env=os.environ):
    a = (cfg or {}).get("sightings") or {}
    on = str(env.get("SIGHTINGS") or "").strip().lower()
    on = (on in ("on", "1", "true", "yes")) if on else bool(a.get("on"))
    if not on:
        return None
    url = (env.get("SIGHTINGS_URL") or a.get("url") or "").strip().rstrip("/")
    if not (re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", url) or re.fullmatch(r"http://(127\.0\.0\.1|localhost):\d{2,5}", url)):
        raise SightingsConfigError(f"sightings are on but their url {url!r} is not an https origin (the Worker's address, no path)")
    return {"url": url, "origin": url}


# the Privacy page's section, only when on (info_pages.privacy); each line is what src/logbook.js and worker/src/sightings.js do
PRIVACY = ("<p>The I saw it form has one unticked box, Send this sighting to Astro Radar to improve Look Up. Only if you tick it, your browser sends the "
           "launch, the five digit ZIP code you typed, what you saw and nothing else: never your note, your name, an account or your position. "
           "The server stores those three things and the day it received them, in a small database, and never your address, device or browser. "
           "We read them one by one against the Look Up estimate for that launch and place, to find where it is wrong, and we do not publish or "
           "sell them. To have a sighting removed, open an issue on the project's GitHub page with the launch and the ZIP code, and it will be deleted. "
           "A sighting you only keep in Your launches never leaves your browser.</p>\n")
