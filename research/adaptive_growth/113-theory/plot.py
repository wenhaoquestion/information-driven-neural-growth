"""Compute two views of the gain from the saved enclosures. Vector TeX on stdout."""
import csv
from fractions import Fraction as Q
from pathlib import Path


def values(file):
    with file.open() as f:
        return {r["quantity"]: (Q(r["lower"])+Q(r["upper"]))/2
                for r in csv.DictReader(f)}


here = Path(__file__).resolve().parent
c = values(here/"certificate.csv")
old = values(here.parent/"101-theory/certificate.csv")


def line(col, pts, width=1.45):
    print(rf"{{\color{{{col}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in pts)+"}%")


def text(x, y, msg, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{msg}}}}}%")


def dot(col, x, y):
    print(rf"{{\color{{{col}}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4.6}}}}}}%")


def protected(x):
    return c["gain_coefficient"]*(x-c["contact"])**2


def gain(q, variant):
    r = c["witness_retention"]
    a = 2*q-1
    return protected(r+(1-r)*a*a)-variant*c["penalty_coefficient"]*a*a/2


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(437,215)%""")
for start, title, legend, low, high, zero, scale, ticks in [
        (30, "Worst population at each rate", "Unrestricted", 0, 1, 87, 1000,
         [-.04, -.02, 0, .02, .04, .06, .08]),
        (258, "One population at a time", "Alternative", .70, .80, 83, 100,
         [-.4, -.2, 0, .2, .4, .6, .8])]:
    text(start, 207, r"\textbf{"+title+"}", "l")
    for dx, name, col in [(0, "Protected", "teal"), (85, legend, "rust")]:
        line(col, [(start+dx, 189), (start+dx+12, 189)], 2)
        text(start+dx+16, 189, name, "l")
    for v in ticks:
        y = zero+scale*v
        line("ink" if v == 0 else "grid", [(start, y), (start+168, y)], .5)
        text(start-5, y, "$"+f"{v:g}"+"$", "r")
    for i in range(5):
        text(start+42*i, 25, f"{low+(high-low)*i/4:g}")
text(114, 9, r"Retention $\rho$")
text(342, 9, r"Target share $q$ at $\rho^\dagger$")
for variant, col in [(1, "rust"), (0, "teal")]:
    left, right = [], []
    for i in range(201):
        r = Q(i, 200)
        q = Q(7, 10)+r/10
        v = old["linked_fee"]-old["gamma"]*r*(1-r) if variant else protected(r)
        left.append((30+168*r, 87+1000*v))
        right.append((258+168*r, 83+100000*gain(q, variant)))
    line(col, left)
    line(col, right)
    dot(col, *right[100])
dot("teal", 30+168*c["contact"], 87)
text(114, 97, r"Zero at $\lambda$")
text(342, 50, r"$-0.237$ at $q=0.75$")
print(r"\end{picture}\endgroup")
