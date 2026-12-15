# Launch alerts: setup (what George does)

Alerts are built and tested but **off**. Nothing changes on astroradar.io until the steps below are done and `data/config.json` says
`"alerts": {"on": true, "url": "<the Worker's address>"}`. Sign in stays off; alerts never need an account.

How it works, in one paragraph: the feed Worker (`worker/`) gets a second Durable Object, `AlertState`, and a cron that runs every
minute. Each minute the feed object refreshes when its Launch Library budget allows and hands its copy to the alert object, which compares
it with the last copy it saw and sends a scrub, slip, hold or liftoff at once, plus the reminders that are due and Go outside. A pre launch
alert is never sent after liftoff. Research and sources: `docs/ALERTS-RESEARCH.md`.

> Phase 16 A3 added regions, crewed only, 30 and 5 minute reminders, the result, quiet hours, Send a test, one message per change and an email
> management page. The numbered steps to go live are in `docs/ALERTS-GO-LIVE.md`; this file keeps the detail behind them.

## The defaults (change any of them by asking)

1. **A bell** ("Get alerts") on every upcoming launch page, every pad page, every provider page and beside Launch details in the main
   page's hero. The sheet offers: this launch, every launch from its pad, every launch of its provider, and Mute Starlink (for pad and
   provider follows; a launch followed by itself is never muted).
2. **Alerts** (Phase 6 defaults): **1 hour before** (60 to 45 minutes before, only while the launch is go), **10 minutes before** (10 to 5
   minutes before, only while go) and **scrub, slip, move earlier or hold** are on for a new subscription. **24 hours before** (24 to 23
   hours, not for a time to be confirmed), **liftoff** and **Go outside** (only with a saved ZIP, only when Look Up says Yes or Likely from
   it, and only when the National Weather Service forecasts under 50% sky cover at liftoff; sent 35 to 10 minutes before a launch that is
   go; no forecast means none) are choices. **Which launches**: by default only launches the saved ZIP rates Yes, Likely or Maybe (the
   site's own model, clouds not counted; `scope: sky`), or "Every launch I follow" (`scope: all`); with no ZIP every launch counts. A
   scrub, slip or hold is told only when liftoff (old or new time) is within 24 hours and this subscription was alerted about the launch
   (the Worker keeps `al:<subscription>:<launch>` until the launch leaves the list) or follows it by itself. Email and push both: every email
   has a one tap unsubscribe.
3. **iPhone:** in Safari the sheet explains Add to Home Screen in three steps and asks nothing; from the Home Screen app it asks permission
   on the tap. Email works everywhere.
4. **Email:** double opt in. The sign up sends one email with a Confirm link; the link opens a page with a Confirm button (a GET changes
   nothing, because mail scanners open links). Every alert email has a visible unsubscribe link and the one click headers (RFC 8058); the
   mail app's Unsubscribe deletes the record in one click, the link opens a page with one Unsubscribe button. Unconfirmed sign ups are
   deleted after 48 hours.
5. **Stored:** only what sending needs (the Privacy page lists it field by field; `tests/test_alerts.py` checks it against the code).
   Deleted at once on unsubscribe or Turn off all alerts, when a push service answers 404 or 410, and 30 days after nothing followed is left.
6. **Limits:** at most 3 confirmation emails per address and 5 sign ups per IP address a day; 100 emails a day in all (Resend's free plan;
   `EMAIL_DAY_MAX` raises it). At most 40 sends per run, the rest a second later.
7. **Messages are in English** for now, in the zone of the browser that signed up. The Spanish pages show the bell and the sheet in Spanish.

## Steps

You need the Cloudflare account the feed Worker uses (or a new free one) and Node 20 or newer. Run everything in `worker/`.

### 1. Make the push keys (once)

```sh
cd worker
npm install
node -e "crypto.subtle.generateKey({name:'ECDSA',namedCurve:'P-256'},true,['sign']).then(async k=>{const b=u=>Buffer.from(u).toString('base64url');console.log('VAPID_PUBLIC='+b(new Uint8Array(await crypto.subtle.exportKey('raw',k.publicKey))));console.log('VAPID_PRIVATE='+(await crypto.subtle.exportKey('jwk',k.privateKey)).d)})"
```

It prints two lines. Keep the private one secret (a password manager); never commit it or paste it into a chat. If it ever leaks, make a
new pair: every browser then has to tap Get alerts again.

### 2. Put the keys and settings in the Worker

```sh
npx wrangler secret put VAPID_PRIVATE      # paste the private key
npx wrangler secret put VAPID_PUBLIC       # paste the public key
npx wrangler secret put VAPID_SUBJECT      # mailto:you@yourdomain or https://astroradar.io/ (Apple refuses localhost)
```

Push now works. To add email, do steps 3 and 4; without them the sheet says email is not available and only offers notifications.

### 3. Email: Resend and the sending domain

1. Sign up at resend.com (free: 3,000 emails a month, 100 a day).
2. Domains, Add Domain: use a subdomain you own, for example `alerts.astroradar.io`. Resend shows DNS records: add them at the domain's
   DNS host (an MX and TXT for SPF, a TXT for DKIM). Add a DMARC record too, at least `_dmarc.alerts.astroradar.io TXT "v=DMARC1; p=none"`
   (Gmail and Yahoo require it). Wait until Resend says Verified.
3. API Keys, Create API Key, permission Sending access, for that domain only.
4. Put it and the rest in the Worker:

```sh
npx wrangler secret put RESEND_KEY         # the re_... key
npx wrangler secret put MAIL_FROM          # Astro Radar <alerts@alerts.astroradar.io>
npx wrangler secret put MAIL_POSTAL        # a real postal address (a PO box is fine): the law (CAN-SPAM) requires one in every email
npx wrangler secret put ALERTS_ORIGIN      # the Worker's address, for the links in emails (step 5 prints it)
```

### 4. Deploy

```sh
npx wrangler deploy
```

This adds the `AlertState` Durable Object (migration v2) and the every minute cron to the existing Worker. Check it:

```sh
curl -s https://astro-radar-feed.<your-subdomain>.workers.dev/alerts/config
```

It should say `{"push":true,"key":"...","email":true}` (email false until step 3 is done).

### 5. Turn the bell on

In `data/config.json`:

```json
"alerts": { "on": true, "url": "https://astro-radar-feed.<your-subdomain>.workers.dev" }
```

The url is the Worker's origin, no path. Commit it on a branch, open a pull request, and merge when the checks pass; the next deploy
shows the bell. (A custom domain for the Worker works too; use that origin.)

### 6. Try it on a real phone

- Android: open a launch page in Chrome, Get alerts, Turn on notifications, allow. Then Turn off all alerts.
- iPhone: open astroradar.io in Safari, Share, Add to Home Screen, open it from the Home Screen, open a launch, Get alerts, Turn on
  notifications, Allow. Lock the phone and wait for the next scrub or reminder.
- Email: sign up, confirm, then use your mail app's Unsubscribe.

`curl -s https://<worker>/alerts/status` is not public; the Cloudflare dashboard's Worker logs show each run.

## What needs a real iPhone (no test can show it)

- That the permission prompt appears from the tap in the Home Screen app, and that a delivered push shows on the lock screen.
- Declarative Web Push on iOS 18.4 and later showing the message with no service worker step, and tapping it opening the launch page.
- Focus modes and Notification Summary holding or delaying an alert.
- Safari clearing the Home Screen app's data after weeks unused (then the bell asks again).
- The email's Unsubscribe button in Apple Mail and Gmail on the phone.

## Rolling back

Set `"on": false` in `data/config.json` (the bell goes with the next deploy). To stop sending at once, delete the `VAPID_PRIVATE` and
`RESEND_KEY` secrets (`npx wrangler secret delete ...`); subscriptions stay stored until deleted from the dashboard or by their own rules.
