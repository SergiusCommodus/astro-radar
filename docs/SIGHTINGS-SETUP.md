# Opt in sightings: setup (George, about 10 minutes)

What it is: the I saw it form on a launch page gets one unticked box, "Send this sighting to Astro Radar to improve Look Up". Only if it is ticked, the browser sends the launch id, a five digit ZIP code and what was seen (plume, trail, dot, jellyfish) to the Worker, which keeps them in a Cloudflare D1 database (free tier). Never the note, a name, an account, or an address. Off until you do the steps below.

1. In `worker/`: `npx wrangler d1 create astro-radar-sightings`. Copy the `database_id` it prints.
2. In `worker/wrangler.toml`, remove the `#` marks on the `[[d1_databases]]` block at the bottom and paste the id.
3. Make the table: `npx wrangler d1 execute astro-radar-sightings --remote --file=sightings.sql`.
4. Deploy the Worker (`npx wrangler deploy`). `POST /sightings` answers 503 until the binding exists.
5. Turn it on for the site: in `data/config.json` add `"sightings": {"on": true, "url": "https://<the Worker address>"}` (or set `SIGHTINGS=on` and `SIGHTINGS_URL` in the deploy). The next deploy adds the box, lets launch pages reach the Worker and adds a section to the Privacy page.

Limits: 5 sightings per caller per 10 minutes (in the Worker's memory only, the address is never stored), 300 rows an hour in all, 512 bytes a request, and one row per launch, ZIP and set of things seen.

Reviewing them: `npx wrangler d1 execute astro-radar-sightings --remote --json --command "SELECT launch, zip, seen, day FROM sightings" > sightings.json`, then `node scripts/sightings_review.mjs sightings.json dist/launches.json` prints each sighting beside what Look Up says for that launch and ZIP (clouds not counted), and counts the ones where someone saw it and Look Up said Unlikely or Below horizon. Read them one by one: a sighting is one person's report, not a measurement. Launches older than the feed's week of recent flights are reported as "not in the feed".

Removing a sighting on request: `npx wrangler d1 execute astro-radar-sightings --remote --command "DELETE FROM sightings WHERE launch='<id>' AND zip='<zip>'"`.
