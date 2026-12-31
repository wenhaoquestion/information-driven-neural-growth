#!/usr/bin/env bash
set -euo pipefail
out=$1
for src in ../197-mechanism/fit ../221-mechanism/assign
do
    g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC "$src.cpp" -o "$out/${src##*/}.so"
done
python3 -B lines.py "$out"
