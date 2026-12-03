# Final PDF review

Final artifact: `output/pdf/retained_moments_and_discovered_directions.pdf`, 23 A4 pages, compiled from `manuscript/main.tex` with latexmk/pdflatex and BibTeX.

All pages were rasterized with pdftoppm at85dpi and visually inspected in contact sheets. The main trajectory figure initially overlapped its legend and axis labels; reserved legend space was added in the figure script, then figures and PDF were regenerated. The affected pages14,15,17,18 and the final reference pages22,23 were inspected again. No clipped content, overlapping equations, missing glyphs, unresolved references or overfull text boxes were observed in the final artifact. The remaining underfull bibliography line warning is spacing, not missing or overflowing content. Scientific figure PDFs remain vector outputs for enlargement.

`latex_build.log` records the build; `rendered/page-*.png` contains the final23pages; `final_pair_*.jpg` records the final inspection of changed pages. Earlier contact sheets may show the intermediate24-page pagination before removal of an unnecessary bibliography page break. They are QA history, not the delivered PDF.
