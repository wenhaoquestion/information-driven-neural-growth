"""Render the first nine rows of each sampling design as LaTeX vector art."""
import csv
import sys
from fractions import Fraction as F

rows = {(r["design"], r["n"]): r for r in csv.DictReader(sys.stdin)}


def label(x, y, side, text):
    print(rf"\put({x},{y}){{\makebox(0,0)[{side}]{{{text}}}}}")


def value(record, key):
    if key == "purchase":
        return F(record[key])
    lo, hi = F(record["fit_lower"]), F(record["fit_upper"])
    assert hi - lo <= F(1, 10**10)
    return (lo+hi)/2


def panel(x0, key, title, ticks, crossing):
    def y(v):
        return round(27 + (float(v)*100 - ticks[0])*101/(ticks[-1]-ticks[0]), 3)

    label(x0, 145, "l", r"\textbf{" + title + "}")
    for t in ticks:
        label(x0-5, y(t/100), "r", f"{t/100:.2f}")
        print(rf"{{\color{{grid}}\put({x0},{y(t/100)}){{\line(1,0){{160}}}}}}")
    for n in range(9):
        label(x0+20*n, 16, "", str(n))
    label(x0+80, 3, "", "One-tick audits")
    floor = value(rows["world", ""], key)
    print(rf"\multiput({x0},{y(floor)})(6,0){{27}}{{\line(1,0){{3}}}}")
    for design, color in (("one", "rust"), ("fresh", "teal")):
        vals = [value(rows[design, str(n)], key) for n in range(9)]
        if design == "fresh":
            assert vals[crossing-1] > floor > vals[crossing]
        coords = [(x0+20*n, y(v)) for n, v in enumerate(vals)]
        print(rf"{{\color{{{color}}}\linethickness{{1.1pt}}")
        print(r"\polyline" + "".join(f"({x},{v})" for x, v in coords))
        for n, (x, v) in enumerate(coords):
            size = 6 if n == crossing and design == "fresh" else 3
            print(rf"\put({x},{v}){{\circle*{{{size}}}}}")
        print("}")


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(412,159)""")
panel(28, "purchase", "Purchase only", range(75, 116, 10), 2)
panel(244, "fit", "Purchase and fit", range(145, 206, 15), 4)
print(r"\end{picture}\endgroup")
