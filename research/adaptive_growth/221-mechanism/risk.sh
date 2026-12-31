#!/usr/bin/env bash
set -euo pipefail
out=$1
for src in grid ../197-mechanism/envelope
do
    g++ -std=c++17 -Wall -Wextra -O3 -fPIC -shared "$src.cpp" -o "$out/${src##*/}.so"
done
python3 -B risk.py "$out"
