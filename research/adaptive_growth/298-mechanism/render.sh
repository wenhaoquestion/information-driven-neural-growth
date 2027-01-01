#!/usr/bin/env bash
set -euo pipefail
out=$1
tectonic --only-cached --outdir "$out" paper.tex
pdftotext -layout paper.pdf "$out/published.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/published.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links.txt"
pdfinfo -url "$out/paper.pdf" | cmp "$out/links.txt" -
echo 'Paper text and links agree.'
