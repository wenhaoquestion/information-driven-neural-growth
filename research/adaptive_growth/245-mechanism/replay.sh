#!/usr/bin/env bash
# Run here with a fresh, existing output directory.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../233-mechanism
    python3 -B audit.py | cmp audit.txt -
)
echo 'Prior screens and flat-fee endpoints match.'
bash build.sh "$out"
cmp anchor.csv "$out/anchor.csv"
python3 -B toll.py "$out" > "$out/table.log"
cmp bounds.csv "$out/bounds.csv"
cmp witness.json "$out/witness.json"
echo 'Charged anchor, all prices and both ratios match.'
python3 -B refit.py "$out" > "$out/fit.log"
cmp fits.csv "$out/fits.csv"
cmp examples.csv "$out/examples.csv"
python3 -B credit.py "$out"
cmp credit.csv "$out/credit.csv"
python3 -B frequency.py "$out"
cmp frequency.csv "$out/frequency.csv"
echo 'Refits, negative anchor and slopes match.'
python3 -B verify.py | cmp verify.txt -
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC ../221-mechanism/grid.cpp -o "$out/grid.so"
python3 -B events.py "$out" | cmp events.txt -
echo 'Dynamic program, ordered events and full grid match.'
python3 -B chart.py "$out/bounds.csv" | cmp chart.tex -
tectonic --only-cached --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links.txt"
pdfinfo -url "$out/paper.pdf" | cmp "$out/links.txt" -
echo 'Plot, paper text and links match.'
