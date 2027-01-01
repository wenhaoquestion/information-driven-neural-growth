#!/usr/bin/env bash
set -euo pipefail
for src in ../161-mechanism/cells ../185-mechanism/price ../221-mechanism/assign sector
do
    g++ -std=c++17 -O3 -Wall -Wextra -fPIC -shared "$src.cpp" -o "$1/${src##*/}.so"
done
python3 -B measure.py "$1" | cmp measure.txt -
cmp columns.csv "$1/columns.csv"
python3 -B witness.py "$1" | cmp witness.txt -
cmp avoid.csv "$1/avoid.csv"
python3 -B sectors.py "$1" | cmp sectors.txt -
cmp sectors.csv "$1/sectors.csv"
python3 -B decision310.py "$1" | cmp decision.txt -
cmp prices.csv "$1/prices.csv"
cmp deletions.csv "$1/deletions.csv"
