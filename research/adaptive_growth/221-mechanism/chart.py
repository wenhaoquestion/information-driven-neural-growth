"""Plot all 99 labeled scores without identifying reflected partitions."""
import csv
import sys

with open(sys.argv[1]) as stream:
    rows = list(csv.DictReader(stream))
assert len(rows)==99
print(r'\begin{picture}(438,173)')
for y in (-10,-5,0,5,10,15):
    yp = 74+5.2*y
    print(r'\put(22,%.2f){\color{%s}\rule{396pt}{.45pt}}' % (yp, 'ink' if y==0 else 'grid'))
    print(r'\put(17,%.2f){\makebox(0,0)[r]{\footnotesize $%d$}}' % (yp,y))
for row in rows:
    i = int(row['score'])
    xp = 20+i*4
    h = float(row['conditional_micro'])*5.2
    if h:
        print(r'\put(%.1f,%.4f){\color{%s}\rule{3.1pt}{%.4fpt}}' %
              (xp-1.55,min(74,74+h),'teal' if h>0 else 'rust',abs(h)))
    if i%10 == 0 or i in (1,99):
        print(r'\put(%d,9){\makebox(0,0){\footnotesize $.%02d$}}' % (xp,i))
print(r'\end{picture}')
