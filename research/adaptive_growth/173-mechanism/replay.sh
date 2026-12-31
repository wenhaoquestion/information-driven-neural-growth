#!/usr/bin/env bash
# Supply an empty directory. Recreate the old policies before changing interfaces.
set -euo pipefail
test "$#" = 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c inputs.sha256
(cd ../161-mechanism && bash replay.sh "$out")
python3 -B certificate.py
python3 -B audit173.py
python3 -B fit.py "$out/cells.so" "$out"
python3 -B compare.py "$out"
python3 -B independent.py "$out/cells.so" > "$out/independent.json"
for item in prices.json scores.csv independent.json
do
    cmp "$item" "$out/$item"
done
python3 -B receipt.py "$out"
mkdir "$out/new-paper"
tectonic --outdir "$out/new-paper" paper.tex
pdftotext -layout paper.pdf "$out/new-paper/released.txt"
pdftotext -layout "$out/new-paper/paper.pdf" "$out/new-paper/rebuilt.txt"
cmp "$out/new-paper/released.txt" "$out/new-paper/rebuilt.txt"
