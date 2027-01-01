#!/usr/bin/env bash
set -euo pipefail
for src in ../161-mechanism/cells ../185-mechanism/price
do
    g++ -std=c++17 -O3 -Wall -Wextra -fPIC -shared "$src.cpp" -o "$1/${src##*/}.so"
done
python3 -B outside.py "$1" | cmp menu.txt -
cmp probes.csv "$1/probes.csv"
python3 -B checks.py | cmp check.txt -
