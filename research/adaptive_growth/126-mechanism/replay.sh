#!/usr/bin/env bash
# Run in the study folder with a new or empty output directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(realpath "$1")
mkdir -p "$out"
test -z "$(ls -A "$out")"
check_result() {
    local file="$1" target="$2"
    shift 2
    python3 -B "$file" "$@" > "$out/$target"
    cmp "$target" "$out/$target"
    printf 'Matched %s\n' "$target"
}
python3 -B inputs.py
for part in boxes refine boundary; do
    g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -shared -fPIC "$part.cpp" -o "$out/lib$part.so"
done
check_result search.py screen.json "$out/libboxes.so"
check_result refine.py refine.json "$out/librefine.so"
check_result boundary.py boundary.json "$out/libboundary.so"
check_result cells_out.py cells.json
check_result accounts.py accounts.json
python3 -B policy.py
check_result reconstruct.py reconstruction.csv
check_result figure.py figure.tex
tectonic --keep-logs -o "$out" paper.tex
pdftotext paper.pdf "$out/original.txt"
pdftotext "$out/paper.pdf" "$out/replay.txt"
cmp "$out/original.txt" "$out/replay.txt"
echo 'Matched extracted PDF text'
