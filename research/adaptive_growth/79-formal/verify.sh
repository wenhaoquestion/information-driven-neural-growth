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
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/stored.XXXXXXXX")
cp Capacity.lean Menu.lean Randomized.lean check.py "$build/"
base=5c3d6a077363bfa3df57028995ca9d580d1a17aa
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
for mod in Batches Mixtures Nested Capacity Menu Randomized; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
python3 -B - <<'PY'
import hashlib
import check
import previous

for d in (3, 4):
    rows, threshold = check.matrix(d)
    old, _, t = previous.matrix(d, 2 << d)
    if rows != old or threshold != t:
        raise ValueError("matrix differs from the released version")
    print(f"d={d} matches release, row bytes SHA256 {hashlib.sha256(b''.join(rows)).hexdigest()}")
PY
