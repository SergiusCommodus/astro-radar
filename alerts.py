"""Launch alerts (docs/ALERTS-SETUP.md): the one switch and the pieces every page shares.

Off unless data/config.json has "alerts": {"on": true, "url": "https://<the Worker>"} or the build has ALERTS=on (ALERTS_URL overrides
the address; "email": true or ALERTS_EMAIL=on adds the email wording to the Privacy page once the Worker has a sending key). Off, the build writes no bell, no script, no style and no new origin in any policy, so the site is exactly what it was.
On, every upcoming launch page, every pad page, every provider page and the main page's hero get a "Get alerts" button (.al-bell),
dist/alerts.js (src/alerts.js with the address filled in) opens the sheet, and each page with a bell may connect to the Worker."""
import html
import os
import re

ON = None  # {"url", "origin"} while a build with alerts on writes its pages; None writes nothing


class AlertsConfigError(ValueError):
    pass


def load(cfg, env=os.environ):
    a = (cfg or {}).get("alerts") or {}
    on = str(env.get("ALERTS") or "").strip().lower()
    on = (on in ("on", "1", "true", "yes")) if on else bool(a.get("on"))
    if not on:
        return None
    url = (env.get("ALERTS_URL") or a.get("url") or "").strip().rstrip("/")
    if not (re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", url) or re.fullmatch(r"http://(127\.0\.0\.1|localhost):\d{2,5}", url)):
        raise AlertsConfigError(f"alerts are on but their url {url!r} is not an https origin (the alert Worker's address, no path)")
    # email is switched on in the Worker (RESEND_KEY); the page cannot know at build time, so the Privacy page's email wording follows this
    # flag ("email": true in data/config.json's alerts, or ALERTS_EMAIL=on). Off by default: push only.
    em = str(env.get("ALERTS_EMAIL") or "").strip().lower()
    em = (em in ("on", "1", "true", "yes")) if em else bool(a.get("email"))
    return {"url": url, "origin": url, "email": em}


def bell(launch=None, pad=None, provider=None, cls="q"):
    """the Get alerts button: what it may follow rides on it as data attributes (alerts.js reads them). '' when alerts are off."""
    if not ON:
        return ""
    e = lambda s: html.escape(str(s or ""), quote=True)
    a = []
    if launch:
        a.append(f'data-al-l="{e(launch[0])}" data-al-ln="{e(launch[1])}"')
    if pad and pad[0]:
        a.append(f'data-al-p="{e(pad[0])}" data-al-pn="{e(pad[1])}"')
    if provider and provider[0] and provider[0] != "other":
        a.append(f'data-al-v="{e(provider[0])}" data-al-vn="{e(provider[1])}"')
    if not a:
        return ""
    return f'<button class="{cls} al-bell" type="button" aria-haspopup="dialog" {" ".join(a)}><span class="al-t">Get alerts</span></button>'


# the sheet's look, on the main page and in launch.css: the space look's tokens with plain fallbacks
CSS = """
.al-bell{cursor:pointer}
.q.al-bell .al-t{color:inherit;font-weight:inherit}
.al-bell.on{color:var(--cool,#9EC1FF)}
.al-dlg{width:min(30rem,calc(100vw - 32px));max-height:calc(100dvh - 32px);overflow:auto;padding:20px 20px 16px;border:0;border-radius:16px;
background:var(--surface-2,#101a3a);color:var(--fg,#E8ECF8);box-shadow:0 20px 60px rgba(0,0,0,.6);font:inherit;font-size:16px;line-height:1.45}
.al-dlg::backdrop{background:rgba(0,0,0,.6)}
.al-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:8px}
.al-h{margin:0;font-size:22px;font-weight:600;letter-spacing:0;text-transform:none}
.al-h3{display:block;margin:16px 0 6px;font-size:16px;font-weight:600}
.al-x{min-width:44px;min-height:44px;border:0;border-radius:22px;background:transparent;color:inherit;font-size:28px;line-height:1;cursor:pointer}
.al-f{border:0;margin:0 0 10px;padding:0}
.al-f legend{padding:0;margin:8px 0 4px;font-weight:600;color:var(--fg-2,#B8C0D8)}
.al-c{display:flex;align-items:center;gap:10px;min-height:44px;cursor:pointer}
.al-c input{width:22px;height:22px;flex:none;accent-color:var(--btn,#5B8DEF)}
.al-c input:disabled+span{opacity:.6}
.al-note{margin:4px 0 8px;color:var(--fg-2,#B8C0D8);font-size:14px}
.al-sum{margin:8px 0;font-size:15px}.al-pre{display:grid;gap:2px;margin:8px 0;padding:10px 12px;border-radius:12px;background:var(--surface-2)}.al-pre small{color:var(--fg-2);font-size:13px}
.al-steps{margin:4px 0 8px;padding-left:22px}
.al-steps li{margin:4px 0}
.al-row{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.al-btn{min-height:48px;padding:0 20px;border:0;border-radius:24px;background:var(--btn,#5B8DEF);color:#fff;font:inherit;font-weight:600;cursor:pointer}
.al-btn:disabled{opacity:.6;cursor:default}
.al-ghost{background:var(--surface,#16214a);color:inherit;box-shadow:inset 0 0 0 1px var(--line-c,rgba(255,255,255,.25))}
.al-lnk{min-height:44px;padding:0 8px;border:0;background:none;color:inherit;font:inherit;text-decoration:underline;cursor:pointer}
.al-em input{flex:1 1 12rem;min-width:0;min-height:48px;padding:0 14px;border:0;border-radius:12px;background:var(--bg,#04050C);color:inherit;font:inherit;
box-shadow:inset 0 0 0 1px var(--line-c,rgba(255,255,255,.25))}
.al-msg{min-height:1.4em;margin:12px 0 0;font-weight:600}
.al-msg:empty{margin:0}
.hero-actions .al-bell{min-height:44px;padding:0 4px;border:0;background:none;color:var(--fg-2,#B8C0D8);font:inherit;font-size:var(--t-s,15px);font-weight:600;
text-decoration:underline;text-decoration-color:rgba(255,255,255,.3);text-underline-offset:3px}
.al-line{margin:8px 0 16px}
.al-more{margin:8px 0}
.al-more summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:600}
.al-sel{min-height:44px;padding:0 10px;border:0;border-radius:12px;background:var(--bg,#04050C);color:inherit;font:inherit;box-shadow:inset 0 0 0 1px var(--line-c,rgba(255,255,255,.25))}
"""


def page_bits(text):
    """a page with a bell: its script (once) and its policy reaching the Worker. Returns the text unchanged when it has no bell."""
    if not ON or "al-bell" not in text:
        return text
    if 'src="/alerts.js"' not in text and 'src="alerts.js"' not in text:
        text = text.replace("</body>", '<script src="/alerts.js" defer></script>\n</body>', 1)
    c = re.search(r"connect-src [^;\"]*", text)
    if c and ON["origin"] not in c.group(0).split():
        text = text.replace(c.group(0), c.group(0) + " " + ON["origin"], 1)
    return text
