# Reading a failed deploy

The site is deployed by `.github/workflows/pages.yml` every 30 minutes and on every push to main. A failed run leaves the site as it was:
the last good deploy stays live, and the page says how old its data is ("Updated N ago"). Nothing is lost; the next run tries again.
`docs/RUNBOOK.md` covers each data source in depth; this page is the five minute version.

## 1. Find the step that failed

Actions → Build and deploy site → the red run → the job `deploy`. The step with the red cross is the one that matters. Lines that say
`error:` in a green step are not the failure.

| Red step | What it means | What to do |
| --- | --- | --- |
| **deploy (actions/deploy-pages)**, "No artifacts named github-pages were found" | GitHub lost or had not yet indexed the files the run had just uploaded. It is on GitHub's side, not ours: it happened on 23, 24, 25, 28 and 30 November and 2 December 2026. | Nothing. The next scheduled run (within 30 minutes) deploys. To hurry it, Re-run failed jobs. Since December 11, 2026 `pages.yml` retries once by itself: the failed deploy step is allowed to fail, the run waits 60 seconds and deploys the same artifact again (the second try's address is used; if it fails too, the run fails). Also lost on 6 and 11 December. |
| **Fetch live launches** | It cannot fail the run (`|| true`); the build keeps the last good feed. | If the data tag says "Updated 2 hours ago" or older, see RUNBOOK, Launch Library down or rate limited. |
| **Fetch Space today** | It cannot fail the run either. The `error: subprocess-exited-with-error` line in it is pip failing to build Pillow 11.0.0 for the runner's Python; the script then installs a wheel itself (`docs/live-data-workflow.md`). | Nothing, unless the run's summary line says `Space today: ... stale` for days. |
| **Build page** | A real problem in our code or data (a Python traceback). | Read the last 30 lines of the step. The same commit should fail `python3 build.py` locally. Fix, or roll back the merge (RUNBOOK). |
| **upload-pages-artifact** | `dist/` too big (GitHub's limit is 10 GB, so unlikely) or a GitHub outage. | Check githubstatus.com; re-run later. |

## 2. Is the live site healthy right now?

```
python3 scripts/health_check.py
```

It checks the page, its script, the feed's age, a launch page, the sitemap and robots.txt, and prints one line per problem (nothing when
healthy). `--max-age 120` sets how old the feed may be in minutes.

## 3. Warnings worth reading

A green run can still carry yellow `::warning` lines on its summary page:

- `Space today: ...` one line per NASA or NOAA source that failed; the page keeps that source's last good copy, marked stale.
- `Statistics record not refreshed, the last copy is kept: ...` the weekly refresh of the Launch statistics record failed (most often a 429
  from Launch Library, whose free limit the runner's shared address may have used). It tries again on the next run, and the page keeps the
  day of the copy it shows.

## 4. When to worry

- Three or more failed runs in a row with the same red step that is not the artifact error.
- A green run whose site still shows "Updated" more than 2 hours old: the feed fetch is failing quietly (Launch Library down or rate
  limited); see RUNBOOK.
