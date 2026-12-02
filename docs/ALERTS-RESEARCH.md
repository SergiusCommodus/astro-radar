# Launch alerts: research (2 December 2026)

What the alert design rests on. Each line has its source; anything that could not be checked says so. The design itself is in
`docs/ALERTS-SETUP.md` (what George must do) and the Alerts section of `worker/README.md` (how it works).

## 1. Web push

**Where it works**
- iOS and iPadOS 16.4 and later: only in a web app added to the Home Screen. A Safari tab cannot ask, and the request must come
  from a tap. https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/
- Apple: call `subscribe` straight from the tap's handler. A push that shows no notification costs the site its permission, so the
  service worker always shows one. https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers
- Chrome 50+, Edge, Firefox 44+, Samsung Internet, Chrome and Firefox on Android; Safari on macOS 16.1+ (full from 18). https://caniuse.com/push-api

**Declarative Web Push** (iOS and iPadOS 18.4, Safari 18.5 on macOS; https://webkit.org/blog/16535/meet-declarative-web-push/)
- The message is JSON: `{"web_push": 8030, "notification": {"title", "body", "navigate", "lang", "dir", "silent", "tag"}}`; `title`
  and `navigate` are required.
- A service worker's `push` event still gets the message and may show it; if it shows nothing, Safari shows the declarative one.
  Browsers without the format handle it in the `push` event. So Radar sends only this format and its service worker shows it.
- Encryption and VAPID: the post says sending is unchanged; nothing says they can be dropped, so both are kept.

**The protocol** (RFC 8030, 8291, 8292; https://www.rfc-editor.org/rfc/rfc8030.html)
- `TTL` is required. Radar sets it to the time left before liftoff for a reminder, so a push service drops it rather than deliver it late.
- `Urgency: high`; `Topic` (at most 32 base64url characters) replaces a waiting message with the same topic: one topic per launch.
- 404 (RFC 8030) and 410 (Apple) mean the subscription is gone: Radar deletes it.
- A body of 4096 bytes or less must be accepted; Radar's messages are under 1 KB.
- Apple: the endpoint is on `web.push.apple.com`; the JWT's `sub` must be an https URL or `mailto:` (never localhost), `exp` at most a day
  ahead; 429 when one device gets too many. https://cdn.jsdelivr.net/npm/web-push@3.6.7/README.md
- `pushsubscriptionchange` has limited support (MDN; Chrome only from 138), so the page sends its current subscription again on every
  visit instead of relying on it.

**Cloudflare limits** (https://developers.cloudflare.com/workers/platform/limits/, .../durable-objects/platform/pricing/)
- 50 outgoing requests per invocation on the Free plan (10,000 on Paid). Radar sends at most 40 per run and chains the Durable Object's
  alarm for the rest.
- Cron triggers: every minute at the finest, 5 per account on Free. Durable Objects on Free: SQLite storage, 100,000 requests and
  100,000 rows written a day, 5 GB stored. An alarm runs at least once and is retried.

## 2. Email

**Providers** (checked 2 December 2026)
- Resend: Free is 3,000 a month and 100 a day (3 domains on the pricing page today); Pro $20 a month for 50,000. https://resend.com/pricing
- Postmark: Free 100 a month. Amazon SES: $0.10 per 1,000, no free tier for new accounts beyond credits. Brevo: 300 a day free with
  its mark. Mailgun: 100 a day (not checked on its own page). Resend is the simplest fit: one HTTPS call, custom headers, free tier.
- Custom headers in Resend: `headers: {'List-Unsubscribe': '<https://...>', 'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click'}`.
  https://resend.com/docs/dashboard/emails/add-unsubscribe-to-transactional-emails

**Rules**
- RFC 8058: one https address with an opaque token; `List-Unsubscribe-Post: List-Unsubscribe=One-Click`; both headers DKIM signed; the
  mail client POSTs with no cookies, and the answer must not be a redirect. https://www.rfc-editor.org/rfc/rfc8058.html
- Gmail and Yahoo: SPF, DKIM, DMARC (`p=none` is enough) aligned with From, one click unsubscribe and a visible link, honored within
  2 days, spam rate under 0.3%. https://support.google.com/a/answer/81126, https://senders.yahooinc.com/best-practices/
- CAN-SPAM: honest From and subject, a valid postal address (a PO box is fine), an opt out that works for 30 days, honored within 10
  business days, free. https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business
- Link scanners (Microsoft Safe Links and others) open GET links in mail, and have unsubscribed whole lists. So a GET of a confirm or
  unsubscribe link only shows a page with one button; the change is the POST from that button or the mail client's one click POST.
  https://techcommunity.microsoft.com/discussions/microsoft-security/atp-safe-links-are-automatically-unsubscribing-users-from-email-lists/205278

## 3. How other launch alerts fail

- Space Launch Now, App Store reviews: "much of the time the alert comes AFTER the launch", and a US only filter still showing New
  Zealand launches; another, notified "for every launch worldwide, regardless of settings".
  https://apps.apple.com/us/app/space-launch-now/id1399715731?see-all=reviews&platform=iphone
- A Google Play reviewer of the same app gets one alert, 3 to 5 minutes after liftoff (seen in search results only).
- Next Spaceflight and Supercluster: only weak evidence (a review saying notifications do not work). RocketLaunch.live: no complaints
  found. No Reddit threads turned up.
- The likely causes (an inference; no developer has said so): alerts scheduled on the phone from an old time fire at that time after a
  slip; a batch job that runs late sends late; filters kept apart from the subscription drift.

**What Radar does about it**
1. The sender lives where the change is seen: every minute a cron asks the feed's Durable Object for its copy and the alert Durable
   Object compares it with the last one it saw, so a scrub, slip or liftoff is queued in the same run and sent at once.
2. Never late: a reminder or Go outside is dropped at send time if the launch has lifted off, is in flight or its time has passed,
   and its push TTL ends at liftoff, so a push service cannot deliver it late either.
3. Filters live with the subscription on the server and are applied at send time; the page sends them again on every visit.
4. At most 40 sends per run, the rest by the next alarm; a 404 or 410 deletes the subscription; a 429 or 5xx waits and tries again
   until the message stops being true.
5. Confirm and unsubscribe change nothing on a GET.
