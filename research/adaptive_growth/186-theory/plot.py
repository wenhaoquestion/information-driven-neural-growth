"""Draw the sharp boundary with all switch points from the rational grid."""
import csv
from fractions import Fraction as Q
from pathlib import Path

with Path(__file__).with_name("frontier.csv").open() as f:
    rows = [tuple(map(Q, row)) for row in list(csv.reader(f))[1:]]


def line(color, points, width=1):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({x:.3f},{y:.3f})" for x, y in points)+"}%")


def label(x, y, text, side=""):
    print(rf"\put({x:.3f},{y:.3f}){{\makebox(0,0)[{side}]{{{text}}}}}%")


def dot(color, x, y):
    print(rf"{{\color{{{color}}}\put({x:.3f},{y:.3f}){{\circle*{{4.5}}}}}}%")


def point(x, y):
    return 37+54*x-9*54, 36+4.25*y


print(r"""\begingroup\sffamily\small\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(435,218)%""")
label(10, 209, r"\textbf{Minimum warning mass moved on unchanged pairs}  ($2048u$)", "l")
for j, (color, name) in enumerate((("rust", "$v=0$"), ("teal", "$v=5/4096$"),
                                   ("ink", "$v$ unrestricted"))):
    x = 38+123*j
    line(color, [(x, 190), (x+21, 190)], 2)
    label(x+26, 190, name, "l")
for y in (0, 5, 10, 15, 20, 25, 31):
    line("grid", [point(9, y), point(16, y)], .65)
    label(30, point(9, y)[1], str(y), "r")
for x in range(9, 17):
    label(point(x, 0)[0], 24, str(x))
label(225, 7, r"Change probability  ($256h$)")
for v, color in [(Q(0), "rust"), (Q(1, 16), "ink"), (Q(5, 4096), "teal")]:
    path = [point(float(256*a), float(2048*u)) for a, b, u, _, _ in rows if b == v]
    line(color, path, 1.7)
    dot(color, *path[-1])
dot("ink", *point(14, 0))
dot("ink", *point(9, 31))
print(r"\end{picture}\endgroup")
