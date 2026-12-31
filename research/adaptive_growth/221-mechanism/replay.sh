#!/usr/bin/env bash
# Run in the study folder with a fresh existing output directory.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../209-mechanism
    python3 -B bounds209.py | cmp results.json -
    python3 -B verify.py | cmp verify.txt -
)
python3 -B common.py > "$out/first.json"
cmp first.json "$out/first.json"
echo 'Corrected controls and initial comparison match.'
bash build.sh "$out"
cmp policy.csv "$out/policy.csv"
python3 -B bills.py "$out" > "$out/bills.json"
cmp bills.json "$out/bills.json"
python3 -B panel.py "$out" > "$out/panel.txt"
cmp panel.csv "$out/panel.csv"
cmp panel.txt "$out/panel.txt"
python3 -B verify.py "$out" > "$out/verify.txt"
cmp verify.txt "$out/verify.txt"
echo 'Refined encoders, bills, panel and vertex checks match.'
bash risk.sh "$out" > "$out/risk.txt"
cmp risk.txt "$out/risk.txt"
echo 'Grid and risk checks match.'
python3 -B chart.py "$out/panel.csv" > "$out/chart.tex"
cmp chart.tex "$out/chart.tex"
tectonic --only-cached --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links.txt"
pdfinfo -url "$out/paper.pdf" | cmp "$out/links.txt" -
echo 'Plot, paper text and links match.'
