"""Draw from saved line slopes and intercepts. Axes are return-loss increases."""
from fractions import Fraction
import csv
from pathlib import Path

with (Path(__file__).resolve().parent/'menu.csv').open() as f:
    rows = list(csv.DictReader(f))


def line(j):
    row = rows[j]
    return (float(row['intercept_lo'])+float(row['intercept_hi']))/2, float(Fraction(row['slope']))


a, b = line(36)
c, e = line(20)
print(r'\begin{picture}(420,154)')
for i in range(6):
    x = 32+39*i
    y = 16+24*i
    print(rf'\put({x},16){{\color{{gray!32}}\line(0,1){{120}}}}')
    print(rf'\put(32,{y}){{\color{{gray!32}}\line(1,0){{195}}}}')
    print(rf'\put({x},6){{\makebox(0,0){{{i*.04:.2f}}}}}')
    print(rf'\put(17,{y}){{\makebox(0,0){{{i*.04:.2f}}}}}')
for color, intercept, slope in [('rust', 0., 1.), ('teal', (a-c)/e, b/e)]:
    y = 16+600*intercept
    z = y+120*slope
    print(rf'\color{{{color}}}\linethickness{{1.2pt}}\qbezier(32,{y:.4f})(129.5,{(y+z)/2:.4f})(227,{z:.4f})')
print(r'\put(32,147){\color{ink}Damage from raising the smaller entry}')
print(r'\put(51,106){\color{teal}\textbf{Lower the larger}}')
print(r'\put(119,41){\color{teal}\textbf{Raise the smaller}}')
print(r'\put(252,119){\color{teal}\textbf{Optimal bit}}')
print(rf'\put(252,103){{\color{{ink}}$a={((a-c)/e):.5f}+{b/e:.5f}d$}}')
print(r'\put(252,80){\color{rust}\textbf{Return alone}}')
print(r'\put(252,64){\color{ink}$a=d$}')
print(r'\put(252,24){\color{ink}Horizontal axis $d$}')
print(r'\put(252,10){\color{ink}Damage from lowering the larger}')
print(r'\end{picture}')
