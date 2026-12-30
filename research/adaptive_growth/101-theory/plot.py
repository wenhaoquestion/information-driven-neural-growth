"""Two vector panels from the saved exact certificate. Round only for display."""
import csv
from fractions import Fraction as Q
from pathlib import Path

with Path(__file__).with_name("certificate.csv").open() as f:
    data = {row["quantity"]: (Q(row["lower"])+Q(row["upper"]))/2
            for row in csv.DictReader(f)}


def label(x, y, s, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{s}}}}}%")


def line(color, points, width=1.5):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points)+"}%")


def dot(col, x, y):
    print(rf"{{\color{{{col}}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4.8}}}}}}%")


def local(t):
    return 28+340*(t-Q(1, 5)), 99+20*(Q(5, 2)-9*(1-Q(24, 25)*t)**2)


def global_gain(r):
    v = data["linked_fee"]-data["gamma"]*r*(1-r)
    return 254+170*r, 81+900*v


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(434,196)%""")
label(28, 188, r"\textbf{Saving from declining}", "l")
label(28, 173, "Given two like current votes", "l")
label(254, 188, r"\textbf{Saving from linkage}", "l")
label(254, 173, "Fair mix, before the record fee", "l")
for x, y0, ystep, values in [(28, 99, 20, [-3, -2, -1, 0, 1, 2]),
                             (254, 81, 900, [-.04, 0, .04, .08])]:
    for v in values:
        y = y0+ystep*v
        line("ink" if v == 0 else "grid", [(x, y), (x+170, y)], .55)
        label(x-5, y, "$"+f"{v:g}"+"$", "r")
for j in range(6):
    label(28+34*j, 22, f"{(2+j)/10:g}")
for j in range(5):
    label(254+42.5*j, 22, f"{j/4:g}")
label(113, 7, r"Posterior weight $t$")
label(339, 7, r"True retention $\rho$")
line("teal", [local(Q(i, 400)) for i in range(80, 281)])
for name, desc, dx, dy, align in [
        ("minus", "Opposite", 5, -6, "l"),
        ("lambda_prior", "Neutral", -4, 11, "r"),
        ("plus", "Like", 5, -8, "l")]:
    x, y = local(data[name])
    dot("teal", x, y)
    label(x+dx, y+dy, desc, align)
line("rust", [global_gain(Q(i, 200)) for i in range(201)])
for i in (0, Q(1, 2), 1):
    dot("rust", *global_gain(i))
label(339, 139, r"$+0.07257$ at both ends")
label(339, 59, r"$-0.04133$")
print(r"\end{picture}\endgroup")
