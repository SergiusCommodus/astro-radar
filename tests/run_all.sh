#!/bin/sh
# Run the browser suites one at a time (Phase 14 M8): each with its own timeout, one summary line per suite, and the full output of a failing or
# timed out suite kept in tests/.run/<suite>.log. Build first (python build.py with a feed). Usage:
#   sh tests/run_all.sh                 every suite below
#   sh tests/run_all.sh flow issues     only these
#   SUITE_TIMEOUT=900 sh tests/run_all.sh   a different limit (seconds, default 900)
# Needs PLAYWRIGHT set to the playwright module (export PLAYWRIGHT=.../node_modules/playwright) when it is not in tests/node_modules.
# Exit status is the number of suites that failed or timed out. It never starts two browser suites at once (they share ports and CPU).
cd "$(dirname "$0")/.." || exit 99
LIMIT="${SUITE_TIMEOUT:-900}"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) export PYTHON="${PYTHON:-py}";; esac   # Windows has py, and node cannot start the bash python3 shim
ALL="fx review zones zipcases embed wall mycard rooms trip trip_offline palette smoke hero flow issues wide states contrast audit lessons academy_year flashcards search calendar map compare satellites print offline_lessons live logbook espanol motion liveview thisday tonightcard interact storage"   # longrun.cjs (about 20 minutes) is run by hand
SUITES="${*:-$ALL}"
mkdir -p tests/.run
bad=0
for s in $SUITES; do
  f="tests/$s.cjs"
  [ -f "$f" ] || { echo "$s: missing"; bad=$((bad + 1)); continue; }
  start=$(date +%s)
  timeout "$LIMIT" node "$f" > "tests/.run/$s.log" 2>&1
  code=$?
  secs=$(( $(date +%s) - start ))
  last=$(tail -n 1 "tests/.run/$s.log" | cut -c1-120)
  if [ "$code" -eq 0 ]; then echo "PASS  $s  ${secs}s  $last"
  elif [ "$code" -eq 124 ]; then echo "HANG  $s  ${secs}s  (timed out after ${LIMIT}s; see tests/.run/$s.log)"; bad=$((bad + 1))
  else echo "FAIL  $s  ${secs}s  exit $code  $last"; bad=$((bad + 1)); fi
done
echo "run_all: $bad failed or hung of $(echo $SUITES | wc -w) suites"
exit "$bad"
