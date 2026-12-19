"""Three quiet pages: About (/about/), Privacy (/privacy/) and Data sources (/data/), written by launch_pages.build_pages next to the launch
pages and sharing their stylesheet and policy (no inline script). Every sentence here says what the code does; check it against src/app.js
and build.py when either changes (who gets what: fetch calls in app.js; what is kept: the store calls, radar.* keys). No hyphens in copy."""
import html

SITE = "https://astroradar.io/"
ISSUES = "https://github.com/SergiusCommodus/astro-radar/issues"
REPO = "https://github.com/SergiusCommodus/astro-radar"


def _a(url, text):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(text)}</a>'


GO = ("cape", "spacecoast", "vandenberg", "starbase", "pad", "ksc", "see", "wall")


def up_link(slug, here, ctx):
    """the section a page sits in, above its title (the guides and pads under Go watch, each provider under Providers)"""
    if here in GO:
        return ctx["crumb"]("/guide/", "Go watch")
    if slug.startswith("provider/"):
        return ctx["crumb"]("/provider/", "Providers")
    if slug.startswith("archive/"):
        return ctx["crumb"]("/archive/", "Archive")
    if slug.startswith("sky-events/"):
        return ctx["crumb"]("/sky-events/", "Sky events")
    return ""


# the faces the first screen uses (the title, the text), fetched with the stylesheet rather than after it: a title that wraps one way in
# the fallback face and another in Barlow Condensed moved the page when the font arrived (0.036 on the statistics page on a slow phone)
PRELOAD = "".join(f'<link rel="preload" as="font" type="font/woff2" href="/fonts/{f}.woff2" crossorigin>\n' for f in ("barlow-condensed-600", "barlow-400"))


def page(slug, title, desc, body, ctx, script=False, here=None, head="", csp=None, image=None, band=None):
    e = html.escape
    script = script or 'data-local="' in body  # a time launch.js shows in the visitor's own zone (UTC only in Nerd mode)
    url = SITE + slug + "/"
    meta = "".join(f'<meta {k}="{n}" content="{e(v)}">\n' for k, n, v in (
        ("name", "description", desc), ("property", "og:type", "website"), ("property", "og:site_name", "Astro Radar"), ("property", "og:url", url),
        ("property", "og:title", title + " · Astro Radar"), ("property", "og:description", desc), ("property", "og:image", image or SITE + "og-image.jpg"),
        ("property", "og:image:width", "1200"), ("property", "og:image:height", "630"), ("name", "twitter:card", "summary_large_image"),
        ("name", "twitter:title", title + " · Astro Radar"), ("name", "twitter:description", desc), ("name", "twitter:image", image or SITE + "og-image.jpg"),
        # alt text for the preview picture (Phase 17 A6): the site's own picture has its description, a page's own card says its title
        ("property", "og:image:alt", title + " · Astro Radar" if image else "Astro Radar over a night view of Earth from orbit"),
        ("name", "twitter:image:alt", title + " · Astro Radar" if image else "Astro Radar over a night view of Earth from orbit")))
    meta += __import__("feeds_page").feeds_head()
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<meta name=\"theme-color\" content=\"#04050C\">\n" + (csp or ctx["csp"]) +
            f"<title>{e(title)} · Astro Radar</title>\n{meta}<link rel=\"canonical\" href=\"{url}\">\n"
            "<link rel=\"icon\" href=\"/favicon-32.png\" type=\"image/png\" sizes=\"32x32\">\n<link rel=\"apple-touch-icon\" href=\"/apple-touch-icon.png\">\n"
            + ctx["manifest"] + PRELOAD + "<link rel=\"stylesheet\" href=\"/launch.css\">\n" + ("<script src=\"/launch.js\" defer></script>\n" if script else "") + head
            + "</head>\n<body>\n" + ctx["top_nav"](here or slug) + "<main class=\"info\" id=\"main\">\n" + up_link(slug, here, ctx)
            + (band if band else f"<h1>{e(title)}</h1>\n") + (ctx["space_switch"](here) if here in ("live", "news", "missions", "sky-events") else "") + body + "\n</main>\n"
            + ctx["site_footer"](here or slug) + "</body>\n</html>\n")


def fold(h2, body):
    """a folded section (Part B, simpler pages): its h2 is the summary line, the rest opens on a tap"""
    return f'<details class="fold">\n<summary>{h2}</summary>\n{body}</details>\n'


def about(ctx, mi, rng):
    body = (
        "<p class=\"sub\">Every rocket launch in the next 30 days, and whether you can see it from your ZIP code.</p>\n"
        "<p>For each launch it says when and where to look, links the official webcast and adds it to your calendar. " + ("Everything works without an account; signing in with your Astro account is optional "
        "(<a href=\"/privacy/#account\">what that keeps</a>).</p>\n" if ctx.get("auth") else "There are no accounts and nothing to sign up for.</p>\n") +
        "<p>Astro Radar is a product of " + _a("https://astrosocial.io", "Astro") + ", the group chat that actually makes plans (Astro is for "
        "people 18 and over). Share to Astro opens Astro with the launch you picked, to send to a chat or make a plan to watch it: "
        "<a href=\"/astro/\">how it works</a>.</p>\n"
        + fold("<h2 id=\"view\">How the view is estimated</h2>",
        "<p>The rating is a modeled estimate, never a promise. For every second of the flight it works out where the rocket is, whether it is "
        "above your horizon, and how it is lit: by the sun, against a dark or a bright sky. How far away people see a launch depends on that "
        f"light: a white trail in daylight out to about {mi(rng.get('day', 200))}, the engine flame at night out to about "
        f"{mi(rng.get('nightFirst', 400))}, and a sunlit plume against a darker sky after sunset or before sunrise out to about "
        f"{mi(rng.get('lit', 950))}. Smaller rockets are fainter.</p>\n"
        "<p>Its limits: the flight's direction is often guessed from the orbit, the climb is a typical one for the rocket, not this flight's, "
        "and clouds count only where the National Weather Service has a forecast for your ZIP code (the page says when they are not counted). "
        "Trees, buildings and hills are not known to it. It leans cautious: a false Yes is worse than a false Maybe. The documented "
        "launches it is checked against are listed in " + _a(REPO + "/blob/main/docs/VISIBILITY.md", "VISIBILITY.md") + ".</p>\n")
        # Phase 20 F3 (docs/FX.md): a short FAQ from what this page already says, one open at a time (name). In the page for everyone since
        # Phase 21 R3: shown after load it moved the page (0.075), and it is content, not an effect
        + '<section class="fx-faq" aria-labelledby="faq">\n<h2 id="faq">Questions</h2>\n'
        + '<details class="fold" name="faq"><summary><h3>Is the rating a promise?</h3></summary><p>No. It is a modeled estimate, and it leans cautious: a false Yes is worse than a false Maybe.</p></details>\n'
        + '<details class="fold" name="faq"><summary><h3>Do I need an account?</h3></summary><p>' + ("No. Everything works without one; signing in with your Astro account is optional." if ctx.get("auth") else "No. There are no accounts and nothing to sign up for.") + '</p></details>\n'
        + '<details class="fold" name="faq"><summary><h3>What does the estimate not know?</h3></summary><p>Trees, buildings and hills, and clouds where the National Weather Service has no forecast for your ZIP code.</p></details>\n'
        + '<details class="fold" name="faq"><summary><h3>Who makes Astro Radar?</h3></summary><p>Astro, the group chat that actually makes plans. Astro is for people 18 and over.</p></details>\n'
        + '<details class="fold" name="faq"><summary><h3>Where do I report a problem?</h3></summary><p>Open an issue on ' + _a(ISSUES, "GitHub") + '.</p></details>\n</section>\n'
        + "<p>Questions, corrections or a broken link: open an issue on " + _a(ISSUES, "GitHub") + ".</p>\n"
        "<p>Writing about Astro Radar? <a href=\"/press/\">Press</a> has the facts and our own logo files.</p>\n")
    return page("about", "About Astro Radar", "What Astro Radar is, how it estimates whether you can see a launch, and how to reach us.", body, ctx, script=True)


# The Privacy page's account section, only when sign in is on (auth.py). Each line is what src/account.js and src/signin.js do; tests/test_signin.py
# checks the keys and the one outside host against the code.
ACCOUNT = (
    "<h2 id=\"account\">If you sign in</h2>\n"
    "<p>Signing in is optional. It uses your Astro account, the same one as on astrosocial.io, through Astro's sign in service (run on "
    "Supabase). Astro is for people 18 and over.</p>\n"
    "<ul class=\"guide\">"
    "<li><b>What you type goes to Astro, not to Astro Radar.</b> With Continue with Astro, the email and password you enter are sent "
    "straight from your browser to Astro's sign in service. With Continue with Google, Google tells Astro's sign in service who you are; "
    "nobody sees your Google password but Google.</li>"
    "<li><b>What is kept in this browser:</b> your session, in local storage as radar.auth: a key that proves you signed in. Its short "
    "part lasts an hour and is renewed while a page is open; Astro's sign in service decides how long the session lasts in all. During a "
    "Google sign in, a one time check value kept beside radar.auth (removed when you come back) and the page to return to "
    "(radar.next, in session storage, gone when you close the tab).</li>"
    "<li><b>What Astro Radar reads from your account:</b> only your Astro name, your planet's look and color, and whether you have confirmed "
    "in Astro that you are 18 or older, to show your name and planet at the top of the page. Until that confirmation, nothing from your "
    "account is shown.</li>"
    "<li><b>What the session can read:</b> the session kept here is your Astro session, the same as in the Astro app. Astro Radar asks it only "
    "for your own profile, but Astro's rules let it read your profile and the profiles of your friends and of the members of your groups, "
    "including the payment names they chose to share in Astro (Venmo, Zelle, PayPal, Cash App, Apple Cash). It lasts until you sign out "
    "or Astro's time limit ends it.</li>"
    "<li><b>Your ZIP code, reminders and settings</b> stay in this browser whether you sign in or not, and are never sent to Astro. Your "
    "launches on the sign in page are the reminders kept in this browser.</li>"
    "<li><b>Sign out</b> ends this browser's session on Astro's sign in service and removes everything it kept here.</li></ul>\n"
    "<p>Your Astro account itself is covered by Astro's " + _a("https://astrosocial.io/privacy/", "privacy policy") + " and "
    + _a("https://astrosocial.io/terms/", "terms") + ".</p>\n")


# The same section for Sign in with Astro (auth.py mode "astro", docs/SIGNIN-ASTRO.md): what src/account_oidc.js and src/signin_oidc.js do.
ACCOUNT_ASTRO = (
    "<h2 id=\"account\">If you sign in</h2>\n"
    "<p>Signing in is optional. It uses your Astro account, the same one as on astrosocial.io. Astro is for people 18 and over.</p>\n"
    "<ul class=\"guide\">"
    "<li><b>What you type goes to Astro, not to Astro Radar.</b> Sign in with Astro sends you to Astro's own page, where you sign in and agree. "
    "Astro Radar never sees your Astro password; Astro sends you back with a one time code that Astro Radar exchanges, from your browser, for "
    "proof of who you are.</li>"
    "<li><b>What Astro Radar reads from your account:</b> only your Astro name, whether you have Astro Plus and whether you have confirmed in "
    "Astro that you are 18 or older, to show your name at the top of the page. Until that confirmation, nothing from your account is shown. "
    "Astro Radar asks for nothing else: no email, no friends, no chats or plans.</li>"
    "<li><b>What is kept in this browser:</b> radar.auth in local storage: your name, whether you have Astro Plus, whether Astro confirmed "
    "your age, an access token that Astro issued and the time it ends (at most an hour). During the round trip, radar.authflow keeps check "
    "values for up to ten minutes and is removed when you come back, and the page to return to (radar.next, in session storage, gone when "
    "you close the tab). Astro Radar sends the access token nowhere but back to Astro, to end it when you sign out.</li>"
    "<li><b>Your ZIP code, reminders and settings</b> stay in this browser whether you sign in or not, and are never sent to Astro. Your "
    "launches on the sign in page are the reminders kept in this browser.</li>"
    "<li><b>Sign out</b> removes everything above from this browser and asks Astro to end the access token. It does not sign you out of "
    "Astro itself.</li></ul>\n"
    "<p>Your Astro account itself is covered by Astro's " + _a("https://astrosocial.io/privacy/", "privacy policy") + " and "
    + _a("https://astrosocial.io/terms/", "terms") + ".</p>\n")
# The Privacy page's page count section, only when page counts are on (analytics.py). What Cloudflare says about its own counter.
COUNTS = (
    "<h2 id=\"counts\">Page counts</h2>\n"
    "<p>To know how many people use Astro Radar, each page loads one small script from Cloudflare Web Analytics. It counts page views, "
    "where a visit came from, the country, the kind of device and browser, and how fast the page loaded. Cloudflare says it sets no "
    "cookies, keeps nothing in your browser's storage, does not fingerprint you and does not follow you to other sites. Nothing you type, "
    "such as your ZIP code, is sent to it. Your browser's do not track setting is not read; if you block the script, the page works the same.</p>\n")
# The Privacy page's error log section, only when the error log is on (errorlog.py). Each line is what src/errors.js and worker/src/errorlog.js do.
ERRORS = (
    "<h2 id=\"errors\">Error reports</h2>\n"
    "<p>When a script on this site fails in your browser, the page sends a short report to Astro Radar's Cloudflare Worker, so a bug you hit can be fixed. It is a report about the page, not about you.</p>\n"
    "<ul class=\"guide\"><li><b>What is sent:</b> the error's message, the name of the script file, the line and column, the page's path (such as /launch/ and the launch's name, never what follows a question mark) and the date. Web addresses in a message are cut to their path, and anything that looks like an email address or a ZIP code is hidden before it is kept.</li>"
    "<li><b>What is not:</b> no cookie, no stored identifier, no IP address, no ZIP code, nothing you typed, and not your browser's full description: only its name and main version, such as Safari 18 on iOS.</li>"
    "<li><b>Limits:</b> at most three different errors per page load; the Worker keeps counts for 30 days (the same error is one line with a number), accepts at most 60 reports an hour and 500 a day for the whole site, and deletes older ones. The weekly summary is read by the site's maintainer.</li></ul>\n")


# The Privacy page's alerts section, only when launch alerts are on (alerts.py). Each line is what src/alerts.js and worker/src/alertstate.js
# do; tests/test_alerts.py checks the key, the hosts and the stored fields against the code.
ALERTS = (
    "<h2 id=\"alerts\">If you turn on launch alerts</h2>\n"
    "<p>Alerts are optional and need no account. They are sent by Astro Radar's alert server, a Cloudflare Worker, which keeps only what "
    "it needs to send them and deletes it when you stop.</p>\n"
    "<ul class=\"guide\">"
    "<li><b>Notifications:</b> your browser gives the alert server an address at its push service (Apple, Google, Mozilla or Microsoft) and "
    "two keys to encrypt each message, so only your browser can read it. The push service delivers the message and sees when one arrives, "
    "but not what it says.</li>"
    "<li><b>Email:</b> your address. We first send one email with a link to confirm; nothing is followed until you press Confirm, and an "
    "address that is never confirmed is deleted after 48 hours. Emails are sent through Resend (resend.com), which receives your address "
    "and each message. To stop misuse of the form, the server counts sign ups per day by a scrambled form of your IP address and per "
    "address, and deletes the counts the next day.</li>"
    "<li><b>With either, the server keeps:</b> what you follow (launches, pads, providers, regions), which alerts you chose, whether Starlink is muted, "
    "whether only crewed launches count, your quiet hours (two hours of the day), whether reminders are held to launches your ZIP may see, your time zone "
    "(to write times in it), the language of the page you signed up on (to write your alerts in it), when you last asked for a test message (to keep it to three an hour) and when you signed up. Only if you choose "
    "Go outside, or keep the default of reminders only for launches you may see from your ZIP: your saved ZIP code and its center's "
    "latitude and longitude, which the server uses to work out the view and, for Go outside, to ask the National Weather Service for the cloud forecast "
    "there. With neither (Every launch I follow, and no Go outside) your ZIP code is never sent.</li>"
    "<li><b>What is kept in this browser:</b> radar.alerts in local storage: a key that lets this browser change or turn off its own alerts, "
    "and a copy of your choices. Once a day, when you open the site, your browser sends its current push address and choices again, since "
    "browsers can change the address without telling anyone. Email alerts keep nothing in this browser.</li>"
    "<li><b>Stopping:</b> Turn off all alerts, the unsubscribe link in every email, or your mail app's Unsubscribe button deletes your "
    "record at once. It is also deleted when the push service says your browser's subscription has ended, and 30 days after nothing you "
    "followed is left. Alerts about a launch end when it leaves the list.</li>"
    "<li><b>Never:</b> your address and choices are used only to send the alerts you asked for. They are not shared, sold or used to "
    "track you.</li></ul>\n")


# The same section while email is off in the Worker (no sending key): push only, no mention of an address, Resend or email links.
ALERTS_PUSH = (
    "<h2 id=\"alerts\">If you turn on launch alerts</h2>\n"
    "<p>Alerts are optional and need no account. They are sent by Astro Radar's alert server, a Cloudflare Worker, which keeps only what "
    "it needs to send them and deletes it when you stop.</p>\n"
    "<ul class=\"guide\">"
    "<li><b>Notifications:</b> your browser gives the alert server an address at its push service (Apple, Google, Mozilla or Microsoft) and "
    "two keys to encrypt each message, so only your browser can read it. The push service delivers the message and sees when one arrives, "
    "but not what it says.</li>"
    "<li><b>The server keeps:</b> what you follow (launches, pads, providers, regions), which alerts you chose, whether Starlink is muted, "
    "whether only crewed launches count, your quiet hours (two hours of the day), whether reminders are held to launches your ZIP may see, your time zone "
    "(to write times in it), the language of the page you signed up on (to write your alerts in it), when you last asked for a test message (to keep it to three an hour) and when you signed up. Only if you choose "
    "Go outside, or keep the default of reminders only for launches you may see from your ZIP: your saved ZIP code and its center's "
    "latitude and longitude, which the server uses to work out the view and, for Go outside, to ask the National Weather Service for the cloud forecast "
    "there. With neither (Every launch I follow, and no Go outside) your ZIP code is never sent.</li>"
    "<li><b>To stop misuse:</b> the server counts sign ups per day by a scrambled form of your IP address (not the address itself) and deletes the counts the next day.</li>"
    "<li><b>What is kept in this browser:</b> radar.alerts in local storage: a key that lets this browser change or turn off its own alerts, "
    "and a copy of your choices. Once a day, when you open the site, your browser sends its current push address and choices again, since "
    "browsers can change the address without telling anyone.</li>"
    "<li><b>Stopping:</b> Turn off all alerts deletes your record at once."
    " It is also deleted when the push service says your browser's subscription has ended, and 30 days after nothing you "
    "followed is left. Alerts about a launch end when it leaves the list.</li>"
    "<li><b>Never:</b> your choices are used only to send the alerts you asked for. They are not shared, sold or used to "
    "track you.</li></ul>\n")




def privacy(ctx):
    on = bool(ctx.get("auth"))
    al = bool(__import__("alerts").ON)
    AL = ALERTS if al and __import__("alerts").ON.get("email") else ALERTS_PUSH
    pc = bool(__import__("analytics").ON)
    er = bool(__import__("errorlog").ON)
    body = (
        "<ul class=\"short\"><li>" + ("No cookies or ads, and only anonymous page counts" if pc else "No cookies, ads or tracking") + (", and no account needed." if on else ", and no accounts.") + "</li>"
        + ("<li>Your ZIP code stays in your browser, unless you choose alerts for launches you may see from it, or Go outside alerts" + (" or choose to send a sighting" if ctx.get("sightings") else "") + ".</li>" if al else "<li>" + ("Your ZIP code stays in your browser unless you choose to send a sighting." if ctx.get("sightings") else "Your ZIP code never leaves your browser.") + "</li>") +
        "<li>The weather service gets your ZIP's rough location, for the forecast.</li></ul>\n"
        + ("<p>Astro Radar has no cookies, no advertising and no analytics or tracking scripts, and everything on it works without an account. "
         "Signing in with your Astro account is optional: <a href=\"#account\">what it keeps and sends</a>. " if on else
         "<p>Astro Radar has no accounts, no sign in, no cookies, no advertising and " + ("no tracking scripts beyond one page counter (<a href=\"#counts\">below</a>). " if pc else "no analytics or tracking scripts. ") + "Signing in with an "
         "Astro account is built but switched off for now; before it is ever turned on, this page will say exactly what it keeps and reads. ")
        + ("The page's security policy lets it load scripts only from this site and from Cloudflare's page counter.</p>\n" if pc else "The page's security policy lets it load scripts only from this site.</p>\n")
        + fold("<h2>What stays in your browser</h2>", "<p>Only these, in your browser's local storage on this device: your home ZIP code and its place name, the reminders you set "
        "and whether Nerd mode is on. They are never sent to Astro Radar. To remove them, clear this site's data in your browser's settings. A copy "
        "of the site's files and the last launch list is also kept on your device so the page works offline.</p>\n")
        + fold("<h2>Launch night mode</h2>", "<p>If you press Use compass in Launch night mode, your phone's compass heading is read in your browser to "
        "turn the arrow, and only while the view is open. It is never kept or sent anywhere, and the browser asks you first where it needs to. "
        "Night mode keeps the screen awake while it is open, where the browser allows it, and stores nothing of its own.</p>\n")
        + fold("<h2 id=\"trip\">Leave by</h2>", "<p>On a launch page, if you type how many minutes your drive takes, this browser keeps that number in local storage (radar.trip) so the next launch page has it. Nothing is sent anywhere, no route or location is looked up, and a leave by time is shown only when a number has been typed. If you press Keep this plan on my phone, this browser also saves that launch page and its place guide in its own cache, separate from the page files, so they read with no signal: at most three launches, each removed six hours after liftoff or when you press Remove the saved plan.</p>")
        + fold("<h2 id=\"fx\">Preview effects</h2>", "<p>If you open a page with ?fx=1 at the end of its address, this browser keeps radar.fx in local storage, so the motion and pointer effects we are trying out stay on as you move between pages; ?fx=0 keeps it too and turns every effect off, the small ones every visitor gets included. On the home page, session storage also keeps radar.fxi, gone when you close the tab, so the short intro plays once a visit. Nothing is sent anywhere.</p>\n")
        + fold("<h2 id=\"lessons\">Astro Academy</h2>", "<p>When you answer a lesson's quiz right, this browser keeps the lesson's name and the day in local storage (radar.lessons), so the Academy can show a Done mark. Nothing is sent anywhere, no score is kept, and Listen uses your browser's own speech voice. A second key (radar.learn) keeps the names of the lessons you chose to Save for later and the names of the lessons you opened, so Flashcards can offer only their words. The same key keeps, for each word you answered on a flashcard, a step from 1 to 4 and the day it is next due for review (1, 3, 7, then 21 days after you knew it, tomorrow when you did not), so Flashcards can offer the words due. It also keeps, for each course whose final check you passed, the course and the day, so its certificate can say you passed. It keeps no score and no count of days. Your year in the Academy is a picture drawn in your browser from the days radar.lessons already keeps; it holds only this year's number of lessons and topics, never a name, a place or the day of the month, and it is not sent anywhere unless you share it. A lesson you open is also saved for reading offline.</p>")
        + fold("<h2 id=\"log\">Your launches</h2>", "<p>If you press I saw it on a launch's page, the launch, the ZIP code or town you typed (never your position), what you saw and your "
        "note are kept in your browser's own database on this device (IndexedDB), with the date you last exported it "
        "(local storage). Nothing of it is sent anywhere" + (" unless you tick Send this sighting (see below)" if ctx.get("sightings") else "") + ": badges and the Year in Launches picture are made in your browser. Export saves it as a "
        "file you keep; Remove, or clearing this site's data, deletes it. On an iPhone, Safari may clear it after a week without a visit unless "
        "Astro Radar is on your Home Screen.</p>\n")
        + (fold("<h2 id=\"sightings\">Sending a sighting</h2>", __import__("sightings").PRIVACY) if ctx.get("sightings") else "")
        + fold("<h2>What leaves your browser</h2>", "<ul class=\"guide\">"
        + ("<li><b>Your ZIP code stays here</b> unless you choose alerts for launches you may see from it, or Go outside alerts (<a href=\"#alerts\">below</a>). The page looks it up" if al else
           "<li><b>Your ZIP code never does.</b> The page looks it up") + " in a table of US ZIP codes it downloads from this site.</li>"
        "<li><b>The National Weather Service</b> (" + _a("https://www.weather.gov/", "weather.gov") + ") receives the latitude and longitude of "
        "your ZIP code's center, rounded to about a kilometer, to send back the forecast sky cover at launch time. The Look up card on a launch page does the same for the ZIP code you type "
        "or have saved.</li>"
        "<li><b>The launch list</b> comes from this site and, when the site uses one, from its own live feed server. When this site's copy is "
        "more than 40 minutes old, your browser asks Launch Library 2 (ll.thespacedevs.com, by The Space Devs) for the latest list itself, "
        "at most every 10 minutes, or every 5 in the hour around a liftoff. Those requests carry nothing about you beyond what every web request carries.</li>"
        "<li><b>Live from space and Space news</b>: while one of those pages is open, your browser asks NASA EPIC (epic.gsfc.nasa.gov, for "
        "the newest picture of Earth), CelesTrak (celestrak.org, for the space station's orbit), NOAA's Space Weather Prediction "
        "Center (services.swpc.noaa.gov), NASA EONET (eonet.gsfc.nasa.gov) and the Spaceflight News API (api.spaceflightnewsapi.net) for "
        "their latest public data. Those requests carry nothing about you beyond what every web request carries. The ISS's next pass over "
        "your saved ZIP code is worked out in your browser; your ZIP code is not sent.</li>"
        "<li><b>Satellites tonight</b>: the orbit data of the space station and Tiangong is written into the page when the site is built (CelesTrak, no key), so your browser asks for nothing. "
        "The passes over a ZIP code you type or have saved are worked out in your browser; the ZIP code is not sent and is kept in this browser like the one on the main page.</li>"
        "<li><b>Share to Astro</b> opens astrosocial.io with the launch you chose (its name, time and link), only when you press it.</li>"
        "<li><b>Talk about it on Astro</b> and <b>Discuss on Astro</b> open astrosocial.io the same way, only when you press them: the first with the launch you chose, the second with a news headline and its publisher's link. Astro decides what happens next, and Astro Radar hosts no conversation of its own.</li>"
        "<li><b>Watch</b> and other links open the provider's or streaming site, only when you press them.</li>"
        + ("<li><b>Page counts</b> go to Cloudflare Web Analytics, which sets no cookies: see <a href=\"#counts\">below</a>.</li>" if pc else "")
        + ("<li><b>Error reports</b> about a script that failed go to Astro Radar's Worker, with nothing about you: see <a href=\"#errors\">below</a>.</li>" if er else "")
        + ("<li><b>Launch alerts</b>, only if you turn them on: see <a href=\"#alerts\">below</a>.</li>" if al else "")
        + ("<li><b>Astro's sign in service</b> (Supabase, the service Astro's accounts run on) hears from your browser only if you sign in, or "
           "once you are signed in: see below.</li>" if on else "") + "</ul>\n"
        "<p>The site is hosted on GitHub Pages, and the live feed, when used, on Cloudflare. Like any web host they receive the usual details "
        "of each request, such as your IP address and browser; Astro Radar adds no tracking to them.</p>\n")
        + (fold(COUNTS.split("\n", 1)[0], COUNTS.split("\n", 1)[1]) if pc else "")
        + (fold(ERRORS.split("\n", 1)[0], ERRORS.split("\n", 1)[1]) if er else "")
        + (fold(AL.split("\n", 1)[0], AL.split("\n", 1)[1]) if al else "")
        + (fold(*(ACCOUNT_ASTRO if (ctx.get("auth") or {}).get("mode") == "astro" else ACCOUNT).split("\n", 1)) if on else "")
        + "<p>Questions: open an issue on " + _a(ISSUES, "GitHub") + ".</p>\n")
    return page("privacy", "Privacy", "What Astro Radar keeps in your browser and what it sends, and to whom: no accounts, no tracking.", body, ctx, script=True)


def data_sources(ctx, feed=None):
    items = [
        ("Launch Library 2", "https://thespacedevs.com/llapi", "by The Space Devs: every launch, its time, status, pad, rocket, orbit, "
         "official webcast and mission description. The site is rebuilt from it every 30 minutes, and while the page is open in a visible tab it checks for a newer copy every minute. "
         "Its record of the year's flown launches and its yearly totals, refreshed about once a week and shown with the day they were fetched, make the Launch statistics page."),
        ("National Weather Service", "https://www.weather.gov/", "the forecast sky cover at launch time for a US ZIP code, asked by your browser."),
        ("NASA", "https://science.nasa.gov/", "the photograph of Earth at night from the International Space Station on the link preview images (ISS030E055569, Johnson Space Center), "
         "the launch areas seen from space on the launch pages (GIBS: MODIS and VIIRS), Earth from a million miles (EPIC), the Earth events "
         "(EONET), the week's asteroids (JPL's close approach data), the picture of the day (APOD) and mission photos (NASA Image and Video "
         "Library), on Live from space and in Space today."),
        ("NOAA Space Weather Prediction Center", "https://www.swpc.noaa.gov/", "solar flares, the Kp index and NOAA's space weather scales, on "
         "Live from space and in Space today."),
        ("Spaceflight News API", "https://www.spaceflightnewsapi.net/", "by The Space Devs: the headlines on Space news. Only each "
         "headline, its publisher, its date and a first line are shown, with a link to the publisher."),
        ("CelesTrak", "https://celestrak.org/", "the orbital elements of the International Space Station and Tiangong, for the ISS on Live from space, the ISS pass card in Nerd mode and Satellites tonight."),
        ("Wikimedia Commons", "https://commons.wikimedia.org/", "provider logos, public domain or CC0."),
        ("OpenStreetMap", "https://www.openstreetmap.org/copyright", "the locations of the Florida viewing places (© OpenStreetMap contributors, ODbL)."),
    ]
    short = {"Launch Library 2": "every launch", "National Weather Service": "clouds at launch time", "NASA": "photos, Earth, asteroids",
             "NOAA Space Weather Prediction Center": "space weather", "Spaceflight News API": "headlines", "CelesTrak": "the ISS's orbit",
             "Wikimedia Commons": "provider logos", "OpenStreetMap": "viewing places"}
    body = ("<p class=\"sub\">Every launch fact comes from these sources. Only the view from your ZIP code is our own estimate.</p>\n"
            "<ul class=\"srcs\">" + "".join(f"<li><b>{_a(u, n)}</b><span>{html.escape(short.get(n, ''))}</span></li>" for n, u, d in items) + "</ul>\n"
            + fold("<h2>What each one gives</h2>", "<p>Astro Radar adds no launch facts of its own: everything it shows about a launch comes from these sources, and the view from your "
            "ZIP code is the site's own modeled estimate (see " + '<a href="/about/">About</a>' + ").</p>\n<ul class=\"guide\">"
            + "".join(f"<li><b>{_a(u, n)}</b>: {html.escape(d)}</li>" for n, u, d in items)
            + "<li><b>ZIP code locations</b>: a table of about 41,700 US ZIP codes with the latitude and longitude of each, kept with the site.</li>"
            + "<li><b>Fonts</b>: Barlow and Barlow Condensed (SIL Open Font License).</li></ul>\n")
            + "<p>When a source is down the page says so, keeps the last good data and labels it; it never shows saved or sample data as live.</p>\n"
            "<p>Corrections: open an issue on " + _a(ISSUES, "GitHub") + ".</p>\n")
    import space_pages
    nums = space_pages.numbers(feed, ctx.get("providers") or {}, ctx["now"])
    if nums:
        import re as _re
        m = _re.match(r'\s*<section class="nums"[^>]*>\s*(<h2[^>]*>.*?</h2>)(.*)</section>\s*$', nums, _re.S)
        nums = fold(m.group(1), m.group(2)) if m else nums
    body = body + nums
    return page("data", "Data sources", "Where Astro Radar's launch, weather, imagery and orbit data come from.", body, ctx)


ASTRO = "https://astrosocial.io"


def astro(ctx, feed):
    """The Astro page (/astro/): what Astro is in its own words (astrosocial.io and its store listing), what Share to Astro does there (astro-app's
    /app/share: sign in, then send to a chat or make it a plan), what Astro gets, and the next launches with a link each. Nothing about Astro
    that its own site does not say; no counts, no users, nothing that looks live. The list is written at build time from the feed."""
    from datetime import datetime
    e = html.escape
    now = ctx["now"]
    rows = []
    for f in (feed or {}).get("launches") or []:
        try:
            when = datetime.fromisoformat(str(f["utc"]).replace("Z", "+00:00"))
        except (KeyError, TypeError, ValueError):
            continue
        if not (f.get("id") and f.get("mis") and f.get("veh")) or f.get("st") == "flight" or when <= now:
            continue
        utc_txt, _ = ctx["when_lines"](when, f.get("tz"), ctx["when_text"])
        pad = (f.get("pad") or {}).get("n") or "Pad not announced yet"
        tbd = ", time to be confirmed" if f.get("st") == "tbd" else ""
        rows.append(f'<li><span class="t"><a href="/launch/{e(f["id"])}/">{e(ctx["short_name"](f.get("mis"), f.get("veh")))}</a>'
                    f'<span>{e(f["veh"])} · {e(pad)}{tbd}</span><span><time datetime="{when.strftime("%Y-%m-%dT%H:%M:%SZ")}" data-local>{e(utc_txt)}</time></span></span>'
                    f'<a class="q" href="{e(ctx["astro_link"](f, when, ctx))}" target="_blank" rel="noopener" '
                    f'aria-label="Make {e(ctx["page_title"](f))} a plan on Astro (opens in a new tab)">Make it a plan</a></li>')
        if len(rows) == 8:
            break
    nxt = ("<ul class=\"ul\">" + "".join(rows) + "</ul>" if rows else
           "<p>The list fills in when the site has live launch data. Every launch on <a href=\"/#launches\">the radar</a> has Share to Astro.</p>")
    body = (
        "<p class=\"sub\">Astro Radar finds the launch. Astro is where you plan to watch it with your friends.</p>\n"
        f"<div class=\"acts\"><a class=\"btn pri\" href=\"{ASTRO}/\" target=\"_blank\" rel=\"noopener\">Get Astro<small>astrosocial.io</small></a>"
        f"<a class=\"q\" href=\"{ASTRO}/install/\" target=\"_blank\" rel=\"noopener\">Add it to your Home Screen</a></div>\n"
        "<h2>What Astro is</h2>"
        "<p>Astro is the group chat that actually makes plans: see who is free and turn it into a plan in one tap. Astro is for people 18 and older.</p>\n"
        + fold("<h3>More about Astro</h3>", "<p>It is private: "
        "your crew, in one star system, with no public feed. Plans have RSVPs, and friends without the app can RSVP from a link.</p>"
        "<p>No download needed: Astro works in the browser on any phone, and you can add it to your Home Screen. It is in private beta, "
        "and Astro Plus is free during the beta.</p>\n") +
        "<h2>Next launches to watch together</h2>\n" + nxt + "\n"
        + fold("<h2>How it works with Astro Radar</h2>", "<ol class=\"steps\">"
        "<li><b>01</b><span><strong>Pick a launch</strong>Press Share to Astro on the radar, a launch page or the list below. Astro opens in a new tab.</span></li>"
        "<li><b>02</b><span><strong>Sign in to Astro</strong>If you are not signed in, Astro asks you to, then brings you back to the same launch.</span></li>"
        "<li><b>03</b><span><strong>Send it to a chat</strong>Astro posts the launch's name, its time in your time zone and its Astro Radar link as a message.</span></li>"
        "<li><b>04</b><span><strong>Or make it a plan</strong>Astro opens a new plan called Watch and the launch's name, with the day and time filled in, for a group or a friend.</span></li>"
        "</ol>\n"
        "<p>A plan needs a launch time still to come. Launch times move: if a launch slips, the plan keeps the time it was made with, so check "
        "the launch on Astro Radar before you go and change the plan if it moved. <a href=\"/#launches\">The radar</a> has the latest time, the "
        "official webcast and whether you could see it from your ZIP code.</p>\n")
        + fold("<h2>What Astro gets from Astro Radar</h2>", "<p>Only what the link carries, and only when you press it: the launch's name, its time and its Astro Radar link. "
        + ("Signing in to Astro Radar is optional and uses your Astro account (see <a href=\"/privacy/#account\">Privacy</a>); "
           "Share to Astro sends Astro nothing else, and your ZIP code, reminders and settings stay in your browser. " if ctx.get("auth") else
           "Astro Radar has no accounts and sends Astro nothing else; your ZIP code, reminders and settings stay in your browser (see "
           "<a href=\"/privacy/\">Privacy</a>). ") +
        "What happens in Astro is covered by Astro's own " + _a(ASTRO + "/privacy/", "privacy policy") + " and " + _a(ASTRO + "/terms/", "terms") + ".</p>\n")
        + "<p class=\"muted\">Astro Radar is a product of Astro. Questions about Astro: support@astrosocial.io. Questions about Astro Radar: "
        + _a(ISSUES, "GitHub issues") + ".</p>\n")
    return page("astro", "Watch launches with friends on Astro",
                "Send a rocket launch from Astro Radar to a group chat on Astro, or make it a plan to watch together. How it works and what Astro gets.",
                body, ctx, script=True)


def write_all(dist, ctx, mi, rng, feed=None):
    """Writes the four pages; returns their URLs for the sitemap."""
    out = []
    for slug, html_text in (("astro", astro(ctx, feed)), ("about", about(ctx, mi, rng)), ("privacy", privacy(ctx)), ("data", data_sources(ctx, feed))):
        (dist / slug).mkdir(exist_ok=True)
        (dist / slug / "index.html").write_text(html_text, encoding="utf-8")
        out.append(SITE + slug + "/")
    return out
