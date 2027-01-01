#!/usr/bin/env bash
# Supply a fresh output directory. Pass "numbers" as the second argument
# to stop after the numerical checks and figure.
set -euo pipefail
test "$#" -ge 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
mkdir "$out/previous"
(cd ../298-mechanism && bash replay.sh "$out/previous" numbers)
echo 'Predecessor replay passed including frozen, average and menu controls.'
bash build.sh "$out"
echo 'Free tables, two grids, both clues, avoidance and sector comparisons matched.'
g++ -std=c++17 -O3 -Wall -Wextra -fPIC -shared ../221-mechanism/grid.cpp -o "$out/grid.so"
python3 -B verify310.py "$out" | cmp verify.txt -
python3 -B chart.py "$out"
cmp chart.tex "$out/chart.tex"
echo 'Ordered checks, independent upper and figure matched.'
if test "${2-}" != numbers
then
    bash render.sh "$out"
fi
