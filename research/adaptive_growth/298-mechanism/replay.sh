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
(
    cd ../285-mechanism
    python3 -B check_spline.py | cmp spline.txt -
    python3 -B decision.py "$out" | cmp decision.txt -
    cmp offers.csv "$out/offers.csv"
    python3 -B ordered_check.py | cmp ordered_check.txt -
    python3 -B events285.py | cmp event.txt -
)
echo 'Prior signed lines, offers, average screen and event counts verified.'
bash build.sh "$out"
echo 'Two scores, all 24 orbit rows and prior margins verified.'
python3 -B support.py "$out" | cmp support.txt -
cmp caps.csv "$out/caps.csv"
python3 -B ordered.py | cmp ordered.txt -
echo 'Support and all caps matched on ordered entries.'
python3 -B example.py "$out" | cmp illustration.txt -
cmp illustration.csv "$out/illustration.csv"
python3 -B chart.py "$out"
cmp chart.tex "$out/chart.tex"
echo 'Fixed Gate illustration matched.'
if test "${2-}" != numbers
then
    bash render.sh "$out"
fi
