#!/usr/bin/env bash
# Run in the study folder. Use an empty output directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(realpath "${1:?supply an empty output directory}")
mkdir -p "$out"
test -z "$(ls -A "$out")"
run_check() {
    local script="$1" artifact="$2"
    shift 2
    python3 -B "$script" "$@" > "$out/$artifact"
    cmp "$out/$artifact" "$artifact"
    printf 'Matched %s\n' "$artifact"
}
run_check menu.py menu.csv
for source in boxes pool gap; do
    g++ -O3 -std=c++17 -ffp-contract=off -Wall -Wextra -shared -fPIC "$source.cpp" -o "$out/lib$source.so"
done
run_check search.py screen.json "$out/libboxes.so"
run_check pool.py pool.json "$out/libpool.so"
run_check gap.py gaps.txt "$out/libgap.so"
run_check bill.py bills.json
python3 -B policy.py
run_check reconstruct.py reconstruction.csv
run_check figure.py figure.tex
tectonic --keep-logs -o "$out" paper.tex
pdftotext paper.pdf "$out/committed.txt"
pdftotext "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/committed.txt" "$out/rebuilt.txt"
echo 'Matched extracted PDF text'
