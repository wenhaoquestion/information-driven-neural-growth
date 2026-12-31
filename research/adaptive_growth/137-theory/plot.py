"""Gross conditional values, from the released certificate of this study."""
import csv
from fractions import Fraction as Q
from pathlib import Path

with Path(__file__).with_name("certificate.csv").open() as f:
    c = {key: (Q(a)+Q(b))/2 for key, a, b in list(csv.reader(f))[1:]}

G, N = (c[key] for key in ("linear", "quadratic"))
F = Q(1, 100)


def line(color, points, width=1.45):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points)+"}%")


def label(x, y, msg, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{msg}}}}}%")


def dot(color, x, y):
    print(rf"{{\color{{{color}}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4.5}}}}}}%")


def panel(left, title, lo, hi, root, color, like):
    def point(v, y):
        return left+168*(1000*v-lo)/(hi-lo), 36+8600*y

    label(left, 199, r"\textbf{"+title+"}", "l")
    for dx, col, desc in [(0, "teal", "Two like votes"), (90, "rust", "One vote")]:
        line(col, [(left+dx, 181), (left+dx+11, 181)], 1.8)
        label(left+dx+15, 181, desc, "l")
    for tick in (0, 5, 10, 15):
        x, y = point(Q(lo, 1000), Q(tick, 1000))
        line("ink" if tick == 10 else "grid", [(x, y), (x+168, y)], .65)
        label(x-5, y, str(tick), "r")
    label(left+5, 130, "Fee", "l")
    for i in range(5):
        label(left+42*i, 22, str(lo+(hi-lo)*i//4))
    label(left+84, 7, r"Prior variance $v$ (thousandths)")
    vs = [Q(lo*160+(hi-lo)*i, 160000) for i in range(161)]
    line("rust", [point(v, c["one_quadratic"]*v*v) for v in vs])
    line("teal", [point(v, like(v)) for v in vs])
    dot(color, *point(c[root], F))


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(436,209)%""")
panel(26, "Flexible installation", 4, 20, "full_root", "teal", lambda v: G*v+N*v*v)
panel(248, "Same installation on both branches", 5, 125, "blind_root", "rust",
      lambda v: c["blind_like_quadratic"]*v*v)
print(r"\end{picture}\endgroup")
