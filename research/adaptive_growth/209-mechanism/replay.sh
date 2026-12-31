#!/usr/bin/env bash
# Never write to the pinned inputs or the released receipts.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../197-mechanism
    python3 -B totals.py | cmp bills.json -
    python3 -B exact.py | cmp exact.txt -
    python3 -B selector.py
)
python3 -B gate.py | cmp pilot.txt -
for src in ../161-mechanism/cells ../185-mechanism/price
do
    g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC "$src.cpp" -o "$out/${src##*/}.so"
done
python3 -B refine.py "$out"
cmp tight.csv "$out/tight.csv"
python3 -B bounds209.py "$out" > "$out/results.json"
python3 -B panel.py "$out"
cmp results.json "$out/results.json"
cmp scores.csv "$out/scores.csv"
python3 -B verify.py > "$out/verify.txt"
cmp verify.txt "$out/verify.txt"
python3 -B risk.py > "$out/risk.txt"
cmp risk.txt "$out/risk.txt"
echo 'Controls, initial pass, refined charges, panel, bills and both audits match.'
python3 -B chart.py | cmp chart.tex -
tectonic --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
echo 'Paper text matches.'
