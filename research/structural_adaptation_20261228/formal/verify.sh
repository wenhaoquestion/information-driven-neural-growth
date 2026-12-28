#!/usr/bin/env bash
# Point TMPDIR at scratch and put Lean 4.34.1 on PATH.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
bin="$(lean --print-prefix)/bin"
version=$("$bin/lean" --version)
echo "$version"
[[ "$version" == "Lean (version 4.34.1,"* ]] || exit 1
export LEAN_NUM_THREADS=1
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch}/relu-price.XXXXXXXX")
cp Price.lean Probe.lean enumerate_fits.py "$build/"
cd "$build"
export LEAN_PATH=.
echo "Scratch build $PWD"
if grep -nEw 'sorry|admit|axiom|unsafe|native_decide' Price.lean Probe.lean; then
    exit 1
fi
{
    sha256sum Price.lean Probe.lean enumerate_fits.py
    "$bin/lean" -j1 -DwarningAsError=true -o Price.olean Price.lean
    "$bin/leanchecker" -v Price
    "$bin/lean" -j1 -DwarningAsError=true --run Probe.lean > prices.txt
    sha256sum prices.txt
    python3 -B enumerate_fits.py < prices.txt
} 2>&1 | tee check.txt
diff -u "$src/receipt.txt" check.txt
