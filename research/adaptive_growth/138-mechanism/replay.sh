#!/usr/bin/env bash
# From this study, supply a new or empty output directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(realpath "$1")
mkdir -p "$out"
test -z "$(ls -A "$out")"
reproduce() {
    local script="$1" file="$2"
    python3 -B "$script" > "$out/$file"
    cmp "$file" "$out/$file"
    printf 'Matched %s\n' "$file"
}
reproduce solve.py bills.json
python3 -B policy.py
reproduce quadrature.py risks.csv
python3 -B audit.py
reproduce figure.py figure.tex
tectonic --keep-logs -o "$out" paper.tex
pdftotext -layout paper.pdf "$out/stored.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/stored.txt" "$out/rebuilt.txt"
echo 'Matched extracted paper text'
