"""Draw the reduction in worst regret from verified risk records."""
import csv
import sys
from fractions import Fraction as Q

data = {(Q(x['r']), int(x['n'])): x for x in csv.DictReader(sys.stdin)}
radii = sorted({r for r, _ in data if r <= 3})


def label(x, y, align, s):
    print(rf"\put({x},{y}){{\makebox(0,0)[{align}]{{{s}}}}}")


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(416,179)""")
for i in range(6):
    label(19, 31+24*i, 'r', i)
    print(rf"{{\color{{grid}}\put(26,{31+24*i}){{\line(1,0){{366}}}}}}")
for i in range(7):
    label(26+61*i, 19, '', f'${Q(i, 16)}$')
label(209, 4, '', r'Drift radius $\delta$')
label(26, 169, 'l', 'Reduction in worst regret')
for n, col, desc, start in [(0, 'ink', 'Disclosure', 192), (64, 'teal', '64 audits', 261),
                            (8, 'rust', '8 audits', 324), (1, 'blue', '1 audit', 378)]:
    coords = []
    for r in radii:
        row = data[r, n]
        risk = Q(row['disclosed']) if not n else (Q(row['lower'])+Q(row['upper']))/2
        coords.append((26+122*float(r), 31+24*float(Q(row['no_audit'])-risk)))
    print(rf"{{\color{{{col}}}\linethickness{{1.1pt}}")
    print(r"\polyline"+''.join(f"({x:.3f},{y:.4f})" for x, y in coords))
    for x, y in coords:
        print(rf"\put({x:.3f},{y:.4f}){{\circle*{{3.5}}}}")
    print(rf"\put({start-7},169){{\circle*{{4}}}}")
    label(start, 169, 'l', desc)
    print("}%")
print(r"\end{picture}\endgroup")
