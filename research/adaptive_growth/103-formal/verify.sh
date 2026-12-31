#!/usr/bin/env bash
# Lean 4.34.1 with leanchecker, GNU sha256sum and Python 3.10 or later.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
sha256sum -c SHA256SUMS
bin="$(lean --print-prefix)/bin"
version=$("$bin/lean" --version)
echo "$version"
[[ "$version" == "Lean (version 4.34.1,"* ]]
python3 --version
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/width.XXXXXXXX")
cp Masks.lean Incidence.lean Threshold.lean check.py "$build/"
base=361036c38043250cf9819783d4a91144fa58cf5f
for file in Batches.lean Mixtures.lean Nested.lean check.py Channel.lean Geometry.lean Decision.lean Grid.lean; do
    case "$file" in
        Channel.lean|Geometry.lean|Decision.lean|Grid.lean) prior=91-formal ;;
        *) prior=67-formal ;;
    esac
    destination="$build/${file/check.py/previous.py}"
    if [[ -f "../$prior/$file" ]]; then
        cp "../$prior/$file" "$destination"
    else
        git show "$base:research/adaptive_growth/$prior/$file" > "$destination"
    fi
done
cd "$build"
sha256sum -c "$src/PREVIOUS.sha256"
export LEAN_NUM_THREADS=1 LEAN_PATH="$PWD${LEAN_PATH:+:$LEAN_PATH}"
if grep -nEw 'sorry|admit|sorryAx|axiom|unsafe|native_decide' *.lean; then
    exit 1
fi
for mod in Batches Mixtures Nested Channel Geometry Decision Grid Masks Incidence Threshold; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
python3 -B - <<'PY'
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb
import check
import previous

rows = [check.original(*s) for s in product(range(16), range(16), range(2))]
old, _, t = previous.matrix(4, 32)
if rows != old or t != 8260:
    raise ValueError("matrix differs from the release")
print("Released row bytes SHA256", sha256(b"".join(rows)).hexdigest())

# Independent classification of ties for one two-bit group. By number of
# flips, the effective counts of correct words are 1, 6, 7, 2, then zero.
g = F(7**6 + 6*7**5 + 7*7**4 + 2*7**3, 8**6)
p = F(sum(comb(9, k)*7**(9-k) for k in range(5, 10)), 8**9)
expected = 33 + 32*(g**4*p + (1-g**4)*(1-p))
with open("results.txt", encoding="utf8") as stream:
    paired = next(line for line in stream if "paired s=2 fees=33" in line)
if expected != F(paired.split("b1=")[1]):
    raise ValueError("grouped calculation disagrees")
print("Independent two-bit calculation agrees exactly")
PY
