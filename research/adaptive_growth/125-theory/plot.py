"""Draw the exact frontier and two per-purchase gain curves, rounded for display."""
import csv
from fractions import Fraction as Q
from pathlib import Path

with Path(__file__).with_name("certificate.csv").open() as f:
    c = {key: (Q(a)+Q(b))/2 for key, a, b in list(csv.reader(f))[1:]}

L, G, N = (c[key] for key in ("contact", "linear", "quadratic"))
H, F = Q(1, 2), Q(1, 100)


def line(color, points, width=1.45):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points)+"}%")


def label(x, y, msg, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{msg}}}}}%")


def dot(x, y):
    print(rf"{{\color{{teal}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4.5}}}}}}%")


def left(e, y):
    return 26+2900*e, 36+1900*y


def right(r, y):
    return 252+172*r, 71+2570*y


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(436,208)%""")
for x, title in ((26, "Maximum regret removed"), (252, "Saving per paid record")):
    label(x, 200, r"\textbf{"+title+"}", "l")
    for dx, col, desc in [(0, "teal", "Optimal"), (80, "rust", "Published mix")]:
        line(col, [(x+dx, 183), (x+dx+12, 183)], 1.8)
        label(x+dx+16, 183, desc, "l")
for ticks, fn in [([0, 20, 40, 60], left), ([-10, 0, 10, 20, 30, 40], right)]:
    for v in ticks:
        x, y = fn(0, Q(v, 1000))
        line("ink" if v == 0 else "grid", [(x, y), (x+172, y)], .55)
        label(x-5, y, "$"+str(v)+"$", "r")
for i in range(4):
    label(26+58*i, 22, str(20*i))
for i in range(5):
    label(252+43*i, 22, f"{i/4:g}")
label(113, 7, r"Allowance $\varepsilon$ (thousandths)")
label(338, 7, r"Retention $r$")
vs = [c["root"]+(c["prior_variance_max"]-c["root"])*i/160 for i in range(161)]
curve = []
for v in vs:
    e = F+G*(H-L)**2+N*v*(v+2*(H-L)**2)
    curve.append(left(e, (G+2*N*v)/4-e))
line("rust", [left(x, c["mixture_slope"]*min(x, F)) for x in (0, F, Q(6, 100))])
line("teal", [left(0, 0), *curve, left(Q(6, 100), c["plateau"])])
dot(*curve[0])
dot(*curve[-1])
label(115, 91, r"$12.44$ at first bend")
rs = [Q(i, 180) for i in range(181)]
line("rust", [right(r, G*(r-L)**2-F) for r in rs])
line("teal", [right(r, (G+2*N*c["root"])*(r-H)**2-c["first_budget"]) for r in rs])
dot(*right(H, -c["first_budget"]))
label(338, 140, r"$+38.85$ at endpoints")
label(338, 83, r"$-12.44$ at one half")
print(r"\end{picture}\endgroup")
