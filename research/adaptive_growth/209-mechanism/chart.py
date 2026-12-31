"""Generate the paper's per-score lower-bound plot from the published panel."""
import csv

with open('scores.csv') as f:
    rows = list(csv.DictReader(f))[49:]
print(r'\begin{picture}(434,175)')
for y in (-10, -5, 0, 5, 10, 15):
    yp = 74+5.2*y
    print(r'\put(20,%.2f){\color{%s}\rule{400pt}{.45pt}}' % (yp, 'ink' if y == 0 else 'grid'))
    print(r'\put(16,%.2f){\makebox(0,0)[r]{\footnotesize $%d$}}' % (yp, y))
for row in rows:
    i = int(row['score'])
    xp = (i-50)*8+24
    h = float(row['Signs-Flag_lo_millionths'])*5.2
    if abs(h) > 1.e-6:
        print(r'\put(%d,%.4f){\color{%s}\rule{6pt}{%.4fpt}}' %
              (xp-3, min(74, 74+h), 'teal' if h>0 else 'rust', abs(h)))
    if i%5 == 0 or i == 99:
        print(r'\put(%d,9){\makebox(0,0){\footnotesize $.%d$}}' % (xp,i))
print(r'\end{picture}')
