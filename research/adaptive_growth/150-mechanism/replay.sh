#!/usr/bin/env bash
# Run from the study with a fresh output directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(realpath "$1")
mkdir -p "$out"
test -z "$(ls -A "$out")"
python3 -B checks.py
for source in boxes slices; do
    g++ -std=c++17 -O3 -Wall -Wextra -ffp-contract=off -shared -fPIC "$source.cpp" -o "$out/$source.so"
done
python3 -B enclose.py "$out/boxes.so" > "$out/bills.json"
cmp bills.json "$out/bills.json"
echo 'Matched bills.json'
python3 -B audit.py "$out/slices.so" 128 256 > "$out/audit.csv"
cmp audit.csv "$out/audit.csv"
echo 'Matched audit.csv'
python3 -B quote.py three
python3 -B quote.py .121
python3 -B quote.py .034 "$out/boxes.so"
tectonic --keep-logs -o "$out" paper.tex
pdftotext -layout paper.pdf "$out/stored.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/stored.txt" "$out/rebuilt.txt"
echo 'Matched extracted paper text'
