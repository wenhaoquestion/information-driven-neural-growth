"""Slope curves for two replacement mechanisms, computed with outward rounding."""
import csv
from fractions import Fraction as Q
from pathlib import Path

from solve import iv, solve

rows = {}
with Path(__file__).with_name("certificate.csv").open() as f:
    for model, mode, timing, e, kind, key, a, b in list(csv.reader(f))[1:]:
        if mode == "full":
            rows[model, timing, e, key] = (Q(a)+Q(b))/2


def line(color, points, width=1.45):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points)+"}%")


def label(x, y, msg, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{msg}}}}}%")


def dot(color, x, y):
    print(rf"{{\color{{{color}}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4.5}}}}}}%")


def panel(model, title, left, end):
    def point(e, slope):
        return left+174*100*e/end, 35+8*slope

    label(left, 199, r"\textbf{"+title+"}", "l")
    for j in range(5):
        y = 35+32*j
        line("ink" if not j else "grid", [(left, y), (left+174, y)], .55)
        label(left-5, y, str(4*j), "r")
        label(left+43.5*j, 22, str(j*end//4))
    label(left+87, 6, r"Replacement budget $\eta$ (\%)")
    for i, (timing, name, color) in enumerate([("select", "Selective", "teal"),
                                               ("advance", "Advance", "rust")]):
        x = left+90*i
        line(color, [(x, 181), (x+12, 181)], 1.8)
        label(x+16, 181, name, "l")
        cutoff = rows[model, timing, "", "fraction"]
        path = []
        for j in range(100):
            eta = Q(end*j, 10000)
            if eta < cutoff:
                row = solve("full", bool(i), model, iv(eta), iv(cutoff))[1]
                path.append(point(eta, Q(row["slope"].pair()[0])))
        line(color, path+[point(cutoff, 0)])
        dot(color, *point(cutoff, 0))


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(438,209)%""")
panel("target", "Targeted replacement", 24, 4)
panel("mixture", "Independent mixture", 247, 12)
print(r"\end{picture}\endgroup")
