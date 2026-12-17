"""CLAUDE.md as a map (Phase 19 E1): every sentence of the long CLAUDE.md before the split must still be somewhere, in CLAUDE.md or in
docs/rules/*.md, word for word. Prints the count and each missing sentence; exits 1 when one is missing.

python scripts/check_claude_map.py --ref <commit before the split> [--out docs/rules/CHECK.md]"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def sentences(text):
    """each line's sentences, cut after a full stop, question mark or colon that is followed by a space; headings and blank lines skipped"""
    out = []
    for ln in text.split("\n"):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        ln = re.sub(r"^(- |\d+\. )", "", ln)
        out += [p for p in (norm(x) for x in re.split(r"(?<=[.?:])\s+", ln)) if len(p) > 2]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True, help="the commit whose CLAUDE.md is the long one")
    ap.add_argument("--out", help="also write the result here")
    a = ap.parse_args(argv)
    old = subprocess.run(["git", "show", f"{a.ref}:CLAUDE.md"], capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=True).stdout
    now = norm("\n".join([(ROOT / "CLAUDE.md").read_text(encoding="utf-8")]
                         + [p.read_text(encoding="utf-8") for p in sorted((ROOT / "docs/rules").glob("*.md")) if p.name != "CHECK.md"]))
    sents = sentences(old)
    missing = [s for s in sents if s not in now]
    lines = [f"# CLAUDE.md split check", "",
             f"`python scripts/check_claude_map.py --ref {a.ref}`: {len(sents)} sentences in the long CLAUDE.md, "
             f"{len(sents) - len(missing)} found word for word in CLAUDE.md and docs/rules/, **{len(missing)} missing**.", ""]
    lines += [f"- {s}" for s in missing]
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
