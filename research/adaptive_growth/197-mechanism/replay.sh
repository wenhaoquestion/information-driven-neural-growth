#!/usr/bin/env bash
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c inputs.sha256
(cd ../185-mechanism && python3 -B result.py | cmp bills.json -)
for src in ../161-mechanism/cells ../185-mechanism/price fit envelope check
do
    g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC "$src.cpp" -o "$out/${src##*/}.so"
done
python3 -B floor.py "$out"
python3 -B fixed.py "$out"
python3 -B sharpen.py "$out"
python3 -B mismatch.py "$out"
python3 -B totals.py "$out" > "$out/bills.json"
for item in lower.csv fixed.csv signed.csv fine.csv full.csv bills.json
do
    cmp "$item" "$out/$item"
done
python3 -B selector.py
python3 -B exact.py > "$out/exact.txt"
cmp exact.txt "$out/exact.txt"
python3 -B check_fit.py "$out" > "$out/audit.txt"
cmp audit.txt "$out/audit.txt"
echo 'All five ledgers, endpoints, bills and both checks match.'
tectonic --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
echo 'Paper text matches.'
