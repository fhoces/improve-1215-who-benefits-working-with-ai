#!/bin/bash
# Usage: bash test/planted.sh <folder of the authors' package>
# Runs a clean copy and compares the outputs, then plants one error at a time in a copy of the code.
root="$(cd "$(dirname "$0")/.." && pwd)"; pkg="$(cd "$1" && pwd)"
new() { t=$(mktemp -d); mkdir "$t/test"; cp -R "$root/code" "$t/code"; cp "$root"/test/*.tsv "$t/test/"; rm -rf "$t/code/__pycache__"; }
new; (cd "$t" && python3 -I code/run_all.py "$pkg" > /dev/null); echo "clean copy: exit code $?"
for f in "$t"/out/*; do cmp -s "$f" "$root/out/$(basename "$f")" && echo "  same: $(basename "$f")" || echo "  DIFFERENT: $(basename "$f")"; done; rm -rf "$t"
plant() { # name, file, old, new
  new
  python3 -I - "$t/code/$2" "$3" "$4" <<'P' || { echo "not planted: $1"; return; }
import sys
p, a, b = sys.argv[1:]
s = open(p).read()
assert s.count(a) == 1
open(p, "w").write(s.replace(a, b))
P
  r=$(cd "$t" && python3 -I code/run_all.py "$pkg" 2>&1); c=$?
  echo "$1: exit code $c, $(echo "$r" | grep -c '^FAIL') lines FAIL (5 without the error), $(echo "$r" | grep '^FAIL.*spread' | wc -l | tr -d ' ') of them on the spreads$(echo "$r" | grep '^Stopped' | sed 's/^/; /')"
  rm -rf "$t"; }
plant "rounds that ran out of time are kept" tier1.py 'd = raw[~(raw["prob"] < 0)].copy()' 'd = raw.copy()'
plant "standard deviation divided by n" tier1.py 'ddof=1' 'ddof=0'
plant "errors without the factor n/(n-k)" stata_like.py ' * n / (n - k)' ''
plant "image 40 counted as under 21" tier2.py 'd["order"] < 40' 'd["order"] <= 40'
plant "participants who did not finish are kept" tier2.py 'd = d[d["participant._index_in_pages"] == LAST_PAGE]' 'pass'
plant "last day of a participant in place of the first" tier2.py 'transform("min")' 'transform("max")'
plant "one wrong answer in the key of the puzzles" tier2.py 'return [k for _, k in sorted(found, key=lambda f: int(f[0]))]' 'return ["0"] + [k for _, k in sorted(found, key=lambda f: int(f[0]))][1:]'
plant "control and AI blocks swapped" tier2.py '.isin([1, 4, 6, 7])' '.isin([2, 3, 5, 8])'
