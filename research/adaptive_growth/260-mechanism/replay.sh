#!/usr/bin/env bash
# Supply one empty output directory. Run from the study directory.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../233-mechanism
    python3 -B audit.py | cmp audit.txt -
    cd ../245-mechanism
    python3 -B verify.py | cmp verify.txt -
)
echo 'Prior screens, perfect-signal fees and crossings match.'
bash build.sh "$out"
cmp lines.csv "$out/lines.csv"
python3 -B example.py "$out" > "$out/example.log"
for f in examples.csv panel.csv
do
    cmp "$f" "$out/$f"
done
echo 'Conditional lines, fixed and responding programs match.'
python3 -B converse.py "$out" > "$out/converse.log"
cmp upper.csv "$out/upper.csv"
python3 -B tolerance.py "$out" | cmp tolerance.txt -
cmp fallback.csv "$out/fallback.csv"
echo 'Pair search, upper bounds, frozen comparator and fallback match.'
python3 -B check.py | cmp check.txt -
python3 -B subset.py | cmp subset.txt -
echo 'Second search, mask quadruples, affine caps and null controls match.'
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC ../221-mechanism/grid.cpp -o "$out/grid.so"
python3 -B events.py "$out" | cmp events.txt -
echo 'Ordered routes and full grids on both sides of the band match.'
tectonic --only-cached --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/released.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/released.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links.txt"
pdfinfo -url "$out/paper.pdf" | cmp "$out/links.txt" -
echo 'Paper text and links match.'
