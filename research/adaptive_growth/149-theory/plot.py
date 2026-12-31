"""Leading slopes and binding protection contacts from the certified model."""
import csv
from fractions import Fraction as Q
from pathlib import Path

from solve import iv, solve

rows = {}
with Path(__file__).with_name("certificate.csv").open() as f:
    for mode, timing, d, kind, key, a, b in list(csv.reader(f))[1:]:
        if mode == "full":
            rows[timing, d, key] = (Q(a)+Q(b))/2


def line(color, points, width=1.45):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points)+"}%")


def label(x, y, msg, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{msg}}}}}%")


def dot(color, x, y):
    print(rf"{{\color{{{color}}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4.5}}}}}}%")


def left(d, y):
    return 24+350*d, 35+8*y


def right(r, y):
    return 247+350*(r-Q(1, 4)), 35+5000*y


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(438,209)%""")
for x, title, legends in [(24, "Regret reduction per allowance", ("Selective", "Advance")),
                          (247, "Slack at the worst historical rate",
                           (r"$\delta=1/8$", r"$\delta=1/4$"))]:
    label(x, 199, r"\textbf{"+title+"}", "l")
    for i, color in enumerate(("teal", "rust")):
        line(color, [(x+90*i, 181), (x+90*i+12, 181)], 1.9)
        label(x+90*i+16, 181, legends[i], "l")
    for j in range(5):
        y = 35+(32 if x == 24 else 30)*j
        line("ink" if j == 0 else "grid", [(x, y), (x+175, y)], .55)
        label(x-4, y, str(j*(4 if x == 24 else 6)), "r")
        label(x+43.75*j, 21, str((j if x == 24 else j+2)/8))
label(111, 6, r"Drift radius $\delta$")
label(334, 6, r"Current retention $r$")
for early, timing, d, col in [(True, "advance", "1/4", "rust"),
                              (False, "select", "1/8", "teal")]:
    end = rows[timing, "", "radius"]
    path = []
    for i in range(101):
        radius = Q(i, 200)
        if radius < end:
            v = solve("full", early, iv(radius))[1]["slope"]
            path.append(left(radius, Q(v.pair()[0])))
    line(col, path+[left(end, 0)])
    dot(col, *left(end, 0))
    B, X, c = [rows["select", d, k] for k in ("B", "contact", "pivot")]

    def slack(r):
        return B*((r-X)**2-2*Q(d)*max(0, c-r))

    grid = sorted([Q(1, 4)+Q(i, 400) for i in range(201)]+[c, X])
    line(col, [right(r, slack(r)) for r in grid])
    dot(col, *right(X, 0))
    if d == "1/8":
        dot(col, *right(X-Q(d), 0))
print(r"\end{picture}\endgroup")
