#!/bin/sh
# Optional PDF export using an already-installed TeX toolchain.
# The primary editable document is opened/compiled with the Codex LaTeX editor.
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
line_dir=$(dirname -- "$script_dir")
tex_cmd=${THEORY_PDFLATEX:-pdflatex}
mkdir -p "$line_dir/output/pdf"
"$tex_cmd" -interaction=batchmode -halt-on-error -output-directory="$line_dir/output/pdf" "$line_dir/manuscript/structural_recourse.tex"
"$tex_cmd" -interaction=batchmode -halt-on-error -output-directory="$line_dir/output/pdf" "$line_dir/manuscript/structural_recourse.tex"
