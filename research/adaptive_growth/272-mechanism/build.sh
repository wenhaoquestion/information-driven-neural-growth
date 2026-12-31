#!/usr/bin/env bash
set -euo pipefail
out=$1
for src in ../161-mechanism/cells ../185-mechanism/price ../221-mechanism/assign
do
    g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC "$src.cpp" -o "$out/${src##*/}.so"
done
python3 -B anchors.py "$out"
