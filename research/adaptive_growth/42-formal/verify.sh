#!/usr/bin/env bash
# Requires Lean 4.34.1 with leanchecker, Python 3.9+ and GNU sha256sum.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
sha256sum -c SHA256SUMS
bin="$(lean --print-prefix)/bin"
version=$("$bin/lean" --version)
echo "$version"
[[ "$version" == "Lean (version 4.34.1,"* ]]
python3 --version
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/selection.XXXXXXXX")
cp Selection.lean Four.lean check.py "$build/"
cd "$build"
export LEAN_NUM_THREADS=1 LEAN_PATH="$PWD${LEAN_PATH:+:$LEAN_PATH}"
if grep -nEw 'sorry|admit|sorryAx|axiom|unsafe|native_decide' Selection.lean Four.lean; then
    exit 1
fi
for mod in Selection Four; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
