#!/usr/bin/env bash
# Run from this directory, with an empty scratch output directory.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../221-mechanism
    python3 -B bills.py | cmp bills.json -
)
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC ../197-mechanism/fit.cpp -o "$out/fit.so"
python3 -B reprice.py "$out"
cmp lines.csv "$out/lines.csv"
python3 -B pilot.py "$out/counts.json" > "$out/pilot.txt"
cmp pilot.txt "$out/pilot.txt"
python3 -B attempts.py "$out/counts.json" > "$out/attempts.txt"
cmp attempts.txt "$out/attempts.txt"
echo 'Predecessor bills, signed fits and initial bracket match.'
bash refinement.sh "$out"
for f in tail.csv band.csv prices.csv
do
    cmp "$f" "$out/$f"
done
python3 -B progress.py "$out" > "$out/progress.txt"
cmp progress.txt "$out/progress.txt"
python3 -B certificate.py "$out" > "$out/certificate.txt"
cmp screen.json "$out/screen.json"
cmp bounds.csv "$out/bounds.csv"
echo 'All integration passes, both screens and 19 budgets match.'
python3 -B audit.py > "$out/audit.txt"
cmp audit.txt "$out/audit.txt"
python3 -B example.py > "$out/example.txt"
cmp example.txt "$out/example.txt"
echo 'Independent audit, decoder tests and fixed bills match.'
python3 -B chart.py "$out/bounds.csv" > "$out/chart.tex"
cmp chart.tex "$out/chart.tex"
tectonic --only-cached --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links.txt"
pdfinfo -url "$out/paper.pdf" | cmp "$out/links.txt" -
echo 'Plot, paper text and links match.'
