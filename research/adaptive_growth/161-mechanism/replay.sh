#!/usr/bin/env bash
# Supply an empty, writable output directory. No output goes to evidence files.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC cells.cpp -o "$out/cells.so"
python3 -B verify.py "$out/cells.so"
python3 -B bounds.py "$out/cells.so" "$out/lines"
python3 -B build.py "$out/cells.so" "$out"
python3 -B audit.py "$out/cells.so" "$out"
sha256sum "$out/lines" "$out/ledger.csv" "$out/bills.json" "$out/audit.json"
cmp knots.txt "$out/lines"
cmp bills.json "$out/bills.json"
cmp audit.json "$out/audit.json"
tectonic --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
