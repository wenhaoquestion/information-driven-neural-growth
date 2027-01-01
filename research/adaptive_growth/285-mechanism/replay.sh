#!/usr/bin/env bash
# Supply an empty directory, optionally followed by 'numbers' to skip the paper.
set -euo pipefail
test "$#" -ge 1 && test -d "$1" && test -z "$(ls -A "$1")" || exit 2
out=$(cd "$1" && pwd -P)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
(
    cd ../272-mechanism
    cp anchors.csv "$out/"
    python3 -B rates.py "$out"
    test "$(sha256sum "$out/rates.csv" | cut -d' ' -f1)" = "$(cat rates.sha256)"
)
echo 'Predecessor coefficients reconstructed.'
bash build.sh "$out"
cmp prices.csv "$out/prices.csv"
cmp splines.csv "$out/splines.csv"
python3 -B check_spline.py | cmp spline.txt -
python3 -B decision.py "$out" | cmp decision.txt -
cmp offers.csv "$out/offers.csv"
python3 -B ordered_check.py | cmp ordered_check.txt -
echo 'Paired prices, all offers, joint screen and strict comparison matched.'
python3 -B example285.py "$out"
cmp scores.csv "$out/scores.csv"
cmp example.csv "$out/example.csv"
python3 -B events285.py | cmp event.txt -
python3 -B figure.py "$out"
cmp bars.tex "$out/bars.tex"
echo 'All ordered event and loss checks passed.'
if test "${2-}" != numbers
then
    bash render.sh "$out"
fi
