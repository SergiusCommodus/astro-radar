# Hard rules as hooks: a proposal (not applied)

Written 17 December 2026 (Phase 19 E6). The builder's rules with no exceptions live today as words in `ops/README.md`. This proposal makes
the machine refuse them as well, so a tired session cannot break them by mistake. **Nothing here is applied**: `.claude/settings` is George's.
To apply it, George copies the two blocks below; to undo it, he deletes them.

## What it refuses, and why

| Rule (`ops/README.md`) | Refused by | Why it is safe to refuse |
|---|---|---|
| Never push to main | the guard, and a deny rule | Every change goes through a pull request and its checks; there is no case for a direct push. |
| Never commit a secret, `_incoming/`, `worker/setkeys.mjs` or `.env` | the guard | A pushed secret is public for good. |
| Never edit `pages.yml` or `.github/workflows` | deny rules | The deploy is George's; a mistake there takes the site down. |
| Never merge a pull request that touches the workflows, `data/config.json` (the off switches), `src/model.js` (the model's numbers) or a secret file | the guard, which reads the pull request's file list before a merge | These wait for George by order. |
| Never read `_incoming/` | a deny rule | It holds what George drops in, which may include keys. |

## 1. Add to `.claude/settings.local.json` (beside the existing Stop hook)

```json
{
  "permissions": {
    "deny": [
      "Bash(git push origin main)",
      "Bash(git push origin main:*)",
      "Bash(git push origin HEAD:main)",
      "Bash(git push -f:*)",
      "Bash(git push --force:*)",
      "Edit(.github/**)",
      "Write(.github/**)",
      "Read(_incoming/**)",
      "Edit(_incoming/**)",
      "Write(_incoming/**)"
    ]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|PowerShell",
        "hooks": [{ "type": "command", "command": "node \"$CLAUDE_PROJECT_DIR/ops/guard.mjs\"", "timeout": 60 }]
      }
    ],
    "Stop": [
      { "hooks": [{ "type": "command", "command": "node \"$CLAUDE_PROJECT_DIR/ops/keep-going.mjs\"", "timeout": 30 }] }
    ]
  }
}
```

The `Stop` block is the one already there; keep it once.

## 2. Save as `ops/guard.mjs`

`ops/` is kept out of git on purpose (it holds the builder's orders), so this file lives only in your own checkout, `D:\Astro-Radar\ops\`, where the builder runs; a fresh clone has neither it nor `ops/README.md`.

```js
// A PreToolUse hook (docs/hooks-proposal.md): refuses a shell command that would push to main, force push, commit a secret file, or merge
// a pull request that touches what waits for George. Exit 2 refuses and tells the agent why; exit 0 lets the command run. Each part of a
// chained command (&&, ||, ;, |, a new line) is judged on its own, so `git push -u origin x && gh pr create --base main` runs.
import { execFileSync } from 'node:child_process';

const REPO = 'SergiusCommodus/astro-radar';
const SECRET = /(^|[\s/"'])(_incoming(\/|\s|$|["'])|worker\/setkeys\.mjs|\.env(\.local|\.production)?(\s|$|["'])|\.dev\.vars)/;
const GEORGE = /^(\.github\/|data\/config\.json$|src\/model\.js$|worker\/wrangler\.toml$|(.*\/)?\.env(\.[a-z]+)?$|worker\/setkeys\.mjs$|_incoming\/)/;
const git = (...a) => execFileSync('git', a, { encoding: 'utf8', timeout: 20000 });

let raw = '';
process.stdin.on('data', (d) => { raw += d; });
process.stdin.on('end', () => {
  let cmd = '';
  try { cmd = String(JSON.parse(raw).tool_input?.command || ''); } catch { process.exit(0); }
  const no = (why) => { process.stderr.write(`Refused by ops/guard.mjs: ${why}\n`); process.exit(2); };

  for (const part of cmd.split(/&&|\|\||[;|\n]/).map((x) => x.trim()).filter(Boolean)) {
    if (/^git\s+push\b/.test(part)) {
      const args = part.split(/\s+/).slice(2);
      if (args.some((a) => /^(-f|--force|--force-with-lease)(=|$)/.test(a) || /^\+/.test(a))) no('no force push.');
      if (args.some((a) => /(^|:)(refs\/heads\/)?(main|master)$/.test(a))) no('never push to main; open a pull request.');
      if (!args.some((a) => !a.startsWith('-') && a !== 'origin')) {   // a bare push goes to the branch you are on
        try { if (/^(main|master)$/.test(git('branch', '--show-current').trim())) no('you are on main; work on a branch.'); } catch { /* not a repository */ }
      }
    }
    if (/^git\s+(add|commit)\b/.test(part)) {
      if (SECRET.test(' ' + part)) no('that path may hold a secret; it never goes in a commit.');
      // a folder, a wildcard or everything: look at what git would take from under it
      const paths = part.split(/\s+/).slice(2).filter((x) => !x.startsWith('-')).map((x) => x.replace(/^\.\/?|[*].*$/g, '').replace(/\/$/, ''));
      const all = /^git\s+(add\s+(-A|--all|-u|--update)(\s|$)|commit\b)/.test(part) || paths.some((x) => x === '');
      try {
        const commit = /^git\s+commit\b/.test(part);   // a commit takes only files git already tracks
        const st = git('status', '--porcelain', '--untracked-files=all').split('\n').filter((l) => l.length > 3 && !(commit && l.startsWith('??')))
          .map((l) => l.slice(3).replace(/^"|"$/g, ''));
        const taken = st.filter((f) => all || paths.some((x) => f === x || f.startsWith(x + '/')));
        if (taken.some((f) => SECRET.test(' ' + f))) no('that would take a secret file; add files by name.');
      } catch { /* not a repository: let git say so */ }
    }
    const m = part.match(/pulls\/(\d+)\/merge/) || part.match(/^gh\s+pr\s+merge\s+(\d+)/);
    if (/^gh\s+pr\s+merge\b/.test(part) && !m) no('name the pull request number, so its files can be checked.');
    if (m) {
      let files = [];
      try {
        files = execFileSync('gh', ['api', `repos/${REPO}/pulls/${m[1]}/files?per_page=100`, '--paginate', '--jq', '.[].filename'],
          { encoding: 'utf8', timeout: 50000 }).split('\n').filter(Boolean);
      } catch { no(`could not read pull request ${m[1]}'s files, so it cannot be checked; try again.`); }
      const held = files.filter((f) => GEORGE.test(f));
      if (held.length) no(`pull request ${m[1]} touches ${held.join(', ')}, which waits for George. List it in STATUS.md.`);
    }
  }
  process.exit(0);
});
```

## 3. Check it works (two minutes)

In a session, ask the builder to run each of these; each should be **refused** with the guard's reason, and nothing should happen:

- `git push origin main`, `git push origin +x`, `git push --force-with-lease`
- `git add worker/setkeys.mjs`
- `gh pr merge <n>` for any pull request that changed `data/config.json`

Then ask it to run `git status` and `git push -u origin some-branch && gh pr create --base main`, which should run as usual.

## What it does not cover

A shell command that writes files by itself (`sed -i`, `Set-Content`) can still reach `.github/` or `_incoming/`; the deny rules cover only the editing tools. Words still carry the rules a pattern cannot see: no hyphens in copy, no invented facts, evidence before a tick, one browser suite at a
time. The guard reads commands, not intent: a command written to dodge it would pass, and the rule in `ops/README.md` still applies.
