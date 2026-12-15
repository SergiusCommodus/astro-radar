# Launch alerts: go live (George and the planner)

Alerts are built, tested and **off**. This is the one list to turn them on, in order. Nothing here goes in the repository except step 11
(a config switch). **Never paste a key into a chat, a commit or an issue.** Background and the older detail: `docs/ALERTS-SETUP.md`,
`docs/ALERTS-DESIGN.md`, `docs/ALERTS-RESEARCH.md`.

## What exists (Phase 16 A3, December 2026)

Choose what to follow: one launch, a pad, a provider, or a region (Florida, California, Texas, the rest of the world, by the pad's state),
held to crewed launches if you like, and by default only launches your saved ZIP may see. Choose what to hear: a day, an hour, 30 minutes,
10 minutes or 5 minutes before; a scrub, slip or hold; liftoff; the result; Go outside. Quiet hours in your own zone (reminders are skipped,
a scrub or result arrives without a sound). Mute Starlink. Send a test (three an hour). Email has double opt in, a one tap unsubscribe and
a page (`/alerts/manage`, linked from every email) to see and change what you get. A scrub or move sends one message with the new time:
a second change within ten minutes replaces the one waiting, at most four a launch. Limits: 20 push sign ups per IP address a day, 5 email
sign ups, 3 confirmation emails per address, 100 emails a day, 3 tests an hour.

What the research could not settle (gaps, not filled from memory): how many people opt in, and which channel (push, email) people prefer
for launch alerts, are unknown until it is on. Reddit, Facebook and YouTube behaviour could not be read. Android and iPhone delivery of a
real push needs a real phone (`docs/IPHONE-CHECK.md`).

## The list

1. **Cloudflare account.** The one the feed Worker already uses (`astro-radar-feed`). You need Node 20 or newer on the machine that deploys.
2. **Make the push keys** (once). In `worker/`: `npm install`, then the one line printed in `docs/ALERTS-SETUP.md` step 1. It prints a
   public and a private key. Keep the private key in a password manager.
3. **Put the push keys in the Worker** (secrets, never the repo): `npx wrangler secret put VAPID_PRIVATE`, `VAPID_PUBLIC`, and
   `VAPID_SUBJECT` (`https://astroradar.io/`).
4. **Email (optional, push works without it).** Resend account (free: 100 a day). Verify a sending subdomain such as
   `alerts.astroradar.io` (the SPF, DKIM and DMARC records Resend shows, added at the DNS host). Create a sending key for that domain only.
5. **Put the email settings in the Worker:** `npx wrangler secret put RESEND_KEY`, `MAIL_FROM` (`Astro Radar <alerts@alerts.astroradar.io>`),
   `MAIL_POSTAL` (a real postal address, a PO box is fine, the law requires one in every email) and `ALERTS_ORIGIN` (the Worker's own address).
6. **Deploy:** `cd worker && npx wrangler deploy`. This adds the alert object and the every minute cron.
7. **Check it:** `curl -s https://<the worker>/alerts/config` says `{"push":true,"key":"...","email":true}` (email false until steps 4 and 5).
8. **Test it from the Worker's side before the site shows anything:** Cloudflare dashboard, Worker, Logs, and watch one cron run per minute
   with no errors.
9. **Optional but wise: a spending alert** in Cloudflare (Notifications, Billing) so a bug never costs money. The free plan covers this.
10. **Planner, before going on:** read the Privacy page text for alerts (it is written and ready, `info_pages.ALERTS`) and confirm the postal
    address and the contact (GitHub issues) are what you want the public to see.
11. **Turn the bell on.** In `data/config.json` set `"alerts": { "on": true, "url": "https://<the worker>" }` (the origin, no path). Open a
    pull request, merge when the checks pass. The next deploy shows "Get alerts" on launch, pad and provider pages and in the hero, and the
    Privacy page gains its alerts section. (This is the one change a builder must not merge alone: it turns on an off switch.)
12. **Try it on real phones:** Android in Chrome (Get alerts, Turn on notifications, Send a test); iPhone in Safari (Add to Home Screen first,
    then from the Home Screen app); email (sign up, confirm, Send a test from the page the email links, then your mail app's Unsubscribe).
    Then walk `docs/IPHONE-CHECK.md`.

## How to test it before it is public

`cd worker && npm test` (71 tests with fake clocks and fake push and mail services), `python -m unittest tests.test_alerts tests.test_info_pages`,
and `node tests/alerts.cjs` after `ALERTS=on ALERTS_URL=http://127.0.0.1:8303 python build.py`. A real push to a real phone is the only
thing these cannot show.

## How to turn it off

- Fastest, at once: `npx wrangler secret delete VAPID_PRIVATE` and `RESEND_KEY`. Nothing more is sent; subscriptions stay stored under their
  own deletion rules.
- On the site: set `"on": false` in `data/config.json` and merge. The bell, the script and the Privacy section go with the next deploy.
- One person: their own Turn off all alerts, the unsubscribe link in any email, or their mail app's Unsubscribe deletes their record.
