#!/usr/bin/env bash
# Lean 4.34.1 with leanchecker, GNU sha256sum, Python 3.10 or later.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
sha256sum -c SHA256SUMS
bin="$(lean --print-prefix)/bin"
version=$("$bin/lean" --version)
echo "$version"
[[ "$version" == "Lean (version 4.34.1,"* ]]
python3 --version
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/noisy.XXXXXXXX")
cp Channel.lean Geometry.lean Decision.lean Grid.lean check.py "$build/"
base=83756df678655f695bfa9cd8f2bff0d36073464f
for file in Batches.lean Mixtures.lean Nested.lean check.py; do
    destination="$build/${file/check.py/previous.py}"
    if [[ -f "../67-formal/$file" ]]; then
        cp "../67-formal/$file" "$destination"
    else
        git show "$base:research/adaptive_growth/67-formal/$file" > "$destination"
    fi
done
cd "$build"
sha256sum -c "$src/PREVIOUS.sha256"
export LEAN_NUM_THREADS=1 LEAN_PATH="$PWD${LEAN_PATH:+:$LEAN_PATH}"
if grep -nEw 'sorry|admit|sorryAx|axiom|unsafe|native_decide' *.lean; then
    exit 1
fi
for mod in Batches Mixtures Nested Channel Geometry Decision Grid; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
python3 -B - <<'PY'
from fractions import Fraction
from hashlib import sha256
from itertools import product
import check
import previous

rows = [check.row(*s) for s in product(range(8), range(8), range(2))]
old, _, t = previous.matrix(3, 16)
if rows != old or t != 1051:
    raise ValueError("matrix differs from the released version")
print("Released row bytes SHA256", sha256(b"".join(rows)).hexdigest())

# A second calculation of the repetition bill, without address confusion tables.
p = Fraction(3271, 524288)
q = 1-p
plain = 49 + 16*(q - (q-p)*q**6)
with open("results.txt", encoding="utf8") as f:
    worst = next(line.split("max=")[1] for line in f if "b=1" in line)
if Fraction(worst) != plain:
    raise ValueError("repetition calculation disagrees")
print("Repetition formula agrees exactly")
PY
