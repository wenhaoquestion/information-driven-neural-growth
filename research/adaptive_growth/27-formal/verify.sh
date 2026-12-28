#!/usr/bin/env bash
# Run from a clean copy under scratch. Requires Lean 4.34.1 and Python 3.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
bin="$(lean --print-prefix)/bin"
version=$("$bin/lean" --version)
echo "$version"
[[ "$version" == "Lean (version 4.34.1,"* ]] || exit 1
export LEAN_NUM_THREADS=1
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch}/paid-queries.XXXXXXXX")
echo "Build directory $build"
cp Paid.lean Table.lean check.py verify.sh "$build/"
cd "$build"
export LEAN_PATH="$PWD${LEAN_PATH:+:$LEAN_PATH}"
if grep -nEw 'sorry|admit|axiom|unsafe|native_decide' Paid.lean Table.lean; then
    exit 1
fi
"$bin/lean" -j1 -DwarningAsError=true -o Paid.olean Paid.lean 2>&1 | tee axioms.txt
diff -u "$src/axioms.txt" axioms.txt
"$bin/leanchecker" -v Paid
"$bin/lean" -j1 -DwarningAsError=true --run Table.lean > table.txt
python3 -B check.py table.txt | tee examples.txt
diff -u "$src/examples.txt" examples.txt
sha256sum -c "$src/SHA256SUMS"
