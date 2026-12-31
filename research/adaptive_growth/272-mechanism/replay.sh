#!/usr/bin/env bash
# Run here with an empty output directory. A second argument 'numbers'
# leaves the PDF comparison for a separate call to render.sh.
set -euo pipefail
test "$#" -ge 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../245-mechanism
    python3 -B verify.py | cmp verify.txt -
    cd ../260-mechanism
    python3 -B subset.py | cmp subset.txt -
)
python3 -B uniform.py | cmp uniform.txt -
echo 'Prior price and deletion checks and uniform null agree.'
bash build.sh "$out"
cmp anchors.csv "$out/anchors.csv"
python3 -B rates.py "$out"
test "$(sha256sum "$out/rates.csv" | cut -d' ' -f1)" = "$(cat rates.sha256)"
python3 -B search.py "$out" | cmp search.txt -
cmp bounds.csv "$out/bounds.csv"
echo 'Both price anchors, screens and direct bounds agree.'
python3 -B paired.py "$out"
python3 -B limit.py "$out" > "$out/limit.log"
python3 -B joint.py "$out" > "$out/joint.log"
for f in paired.csv later.csv limits.csv later_limits.csv joint.csv
do
    cmp "$f" "$out/$f"
done
echo 'Signed splines, shared assignments and joint upper agree.'
python3 -B frequency_bounds.py "$out" | cmp frequency.txt -
python3 -B recheck.py | cmp recheck.txt -
python3 -B examples.py "$out" > "$out/examples.log"
cmp scores.csv "$out/scores.csv"
cmp examples.csv "$out/examples.csv"
echo 'Independent search and examples agree.'
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC ../221-mechanism/grid.cpp -o "$out/grid.so"
python3 -B ordered.py "$out"
if test "${2-}" != numbers
then
    bash render.sh "$out"
fi
