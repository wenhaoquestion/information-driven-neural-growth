"""Generate the budget plot in paper.tex from check.py output."""
import csv
from fractions import Fraction as Q
import sys

rows = [r for r in csv.DictReader(sys.stdin)
        if (r["d"], r["r"], r["m"]) == ("1/2", "1", "8")]
assert [int(r["n"]) for r in rows] == list(range(9))


def label(x, y, align, content):
    print(rf"\put({x},{y}){{\makebox(0,0)[{align}]{{{content}}}}}")


print(r"""\begingroup\sffamily\footnotesize
\setlength{\unitlength}{1pt}
\begin{picture}(384,158)
\color{ink}""")
label(28, 150, "l", "Critical probe price")
for tick in range(0, 11, 2):
    y = 30 + 10*tick
    print(rf"{{\color{{grid}}\put(28,{y}){{\line(1,0){{272}}}}}}")
    label(22, y, "r", tick)
for n in range(9):
    label(28+34*n, 19, "", n)
label(164, 3, "", "Total probe cap")
ref = 30 + 10000/1024
print(rf"\multiput(28,{ref})(8,0){{34}}{{\line(1,0){{4}}}}")
for key, text, color in [("adaptive_price", "Sequential", "teal"),
                         ("fixed_price", "Fixed", "rust")]:
    points = [(28+34*i, 30+10000*float(Q(row[key]))) for i, row in enumerate(rows)]
    print(rf"{{\color{{{color}}}\linethickness{{1.1pt}}")
    print(r"\polyline" + "".join(f"({x},{y:.3f})" for x, y in points))
    for x, y in points:
        print(rf"\put({x},{y:.3f}){{\circle*{{4}}}}")
    label(308, round(points[-1][1], 2), "l", text)
    print("}")
print(r"\end{picture}\endgroup")
