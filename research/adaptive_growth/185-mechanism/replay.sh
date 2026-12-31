#!/usr/bin/env bash
# Supply one empty output directory. Never rebuild over the receipts.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c inputs.sha256
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC ../161-mechanism/cells.cpp -o "$out/cells.so"
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC price.cpp -o "$out/price.so"
python3 -B sweep.py "$out"
python3 -B circuit.py "$out"
python3 -B report.py "$out" > "$out/pilot.json"
python3 -B refine.py "$out"
python3 -B result.py "$out" > "$out/bills.json"
for item in program.csv dual.csv pilot.json refine.csv bills.json
do
    cmp "$item" "$out/$item"
done
python3 -B audit.py "$out" > "$out/audit.txt"
cmp audit.txt "$out/audit.txt"
tectonic --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
echo 'All three ledgers, both reports, checks and paper text match.'
