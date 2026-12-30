"""Plot the exact service and timing comparisons from the saved coefficients."""
import csv
from fractions import Fraction as F

with open("profiles.csv") as f:
    polynomials = {(int(r["phase"]), int(r["probes"]), r["menu"]):
                   tuple(F(r[name]) for name in ("c0", "c1", "c2"))
                   for r in csv.DictReader(f)}
with open("switches.csv") as f:
    cuts = [(F(r["lower"])+F(r["upper"]))/2 for r in csv.DictReader(f)]


def cost(r, mode="late", k=2):
    a, b, c = polynomials[sum(r >= cut for cut in cuts), k, mode]
    return a+r*(b+r*c)


def label(x, y, s, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{s}}}}}%")


def line(color, data, width=1.2):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in data)+"}%")


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(433,198)%""")
label(22, 189, r"\textbf{Worst expected regret}", "l")
label(248, 189, r"\textbf{Saving from waiting to install}", "l")
for x, y, col, desc in [(22,174,"teal","Two probes"), (113,174,"blue","One probe"),
                         (22,161,"ink","No probes"), (113,161,"rust","One port")]:
    line(col, [(x,y),(x+10,y)], 1.6)
    label(x+14, y, desc, "l")
label(248, 174, "Against optional use of a prepaid port", "l")
label(248, 161, "Both policies buy two probes", "l")
for i in range(5):
    y = 31+29*i
    for start in (22, 248):
        line("grid", [(start, y), (start+176, y)], 0.5)
    label(17, y, 8+5*i, "r")
    label(243, y, f"{i/10:g}", "r")
    label(22+44*i, 18, f"{i/4:g}")
    label(248+44*i, 18, f"{0.4+i/10:.1f}")
for start in (22, 248):
    label(start+88, 4, r"Retention probability $\rho$")
rs = sorted(set(cuts+[F(i, 160) for i in range(161)]))
for color, k, menu in [("ink", 0, "late"), ("blue", 1, "late"),
                       ("rust", 2, "one"), ("teal", 2, "late")]:
    line(color, [(22+176*r, 31+(cost(r, menu, k)-8)*F(29,5)) for r in rs])


def point(r):
    return 248+440*(r-F(2,5)), 31+290*(cost(r, "optional")-cost(r))


for i, r in enumerate(cuts, 1):
    x, y = point(r)
    line("grid", [(x,31), (x,147)], 0.65)
    label(x, y+10 if i in (1, 2, 4) else y-10, f"${i}$")
line("teal", [point(r) for r in rs if F(2,5) <= r <= F(4,5)], 1.6)
for x, y in map(point, cuts):
    print(rf"{{\color{{teal}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4}}}}}}%")
print(r"\end{picture}\endgroup")
