# Error log: setup

The page can report its own script errors to the Worker, so a bug a visitor hits on a phone is not invisible. It is **off** until you turn it on; off, the site is exactly what it was. What is sent and kept is on the Privacy page (shown only when it is on) and in `worker/src/errorlog.js`.

1. Deploy the Worker with the new Durable Object (it is in `worker/wrangler.toml`, migration v3): `cd worker && npx wrangler deploy`.
2. Set the key that lets the weekly summary read the log: `npx wrangler secret put ERRORS_KEY` and paste any long random string. Never put it in a file or in chat.
3. Turn on reporting: in `data/config.json` set `"errors": {"on": true, "url": ""}` (an empty url uses the feed Worker's address, `feedUrl`) or build with `ERRORS=on` (and `ERRORS_URL` for another Worker). Merge and deploy the site.
4. For the weekly summary, add to the GitHub repository (Settings, Secrets and variables, Actions) the secret `ERRORS_KEY` (the same string) and the variable `ERRORS_URL` (the Worker's address). Without them the workflow `errors-weekly.yml` does nothing. Every Monday it opens an issue labelled `errors` only if there were errors.
5. To check by hand: `ERRORS_URL=... ERRORS_KEY=... python3 scripts/errors_summary.py`.

Limits (in the Worker): 60 reports an hour and 500 a day for the whole site, 50 different errors a day, 30 days kept, 2 KB a report; the page sends at most three different errors per page load. What to do with a report: find the script and line in the table, reproduce on the page and browser it names, fix it, and add a test. Tests: `worker/test/errorlog.test.mjs`, `tests/test_errorlog.py`, `tests/test_errors_summary.py`.
