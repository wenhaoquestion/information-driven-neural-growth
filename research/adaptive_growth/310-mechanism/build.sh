#!/usr/bin/env bash
set -euo pipefail
for src in ../161-mechanism/cells ../185-mechanism/price
do
    g++ -std=c++17 -O3 -Wall -Wextra -fPIC -shared "$src.cpp" -o "$1/${src##*/}.so"
done
python3 -B measure.py "$1" | cmp measure.txt -
cmp columns.csv "$1/columns.csv"
