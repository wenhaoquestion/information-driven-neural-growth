#!/usr/bin/env bash
set -euo pipefail
out=$1
for src in ../161-mechanism/cells ../185-mechanism/price
do
    g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC "$src.cpp" -o "$out/${src##*/}.so"
done
python3 -B polish.py "$out"
python3 -B reference.py "$out"
