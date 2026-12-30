"""Vector figure for the two distinct roles of retention. Uses the saved certificates."""
import csv
from fractions import Fraction as Q

with open("certificates.csv") as f:
    late, prepaid, *_ = list(csv.DictReader(f))


def excess(row, r):
    # Evaluated at the delivered rational policy.
    t, w, d = (Q(row[key]) for key in ("left", "skip_left", "slope"))
    c = Q(5, 2) if row["menu"] == "late" else Q(2)
    at_t = -Q(3321, 400)*t*t + w*Q(25, 128)*(9*(1-Q(24, 25)*t)**2-c)
    return at_t-d*(r-t)


def known(r, price):
    return -Q(3321, 400)*r*r - sum(
        p*max(0, price-9*(1-m*r)**2)
        for m, p in [(Q(24, 25), Q(25, 128)), (Q(3, 4), Q(1, 2))])


def yleft(r):
    return excess(late, r)-known(r, Q(5, 2))


def yright(r):
    return known(r, Q(2))-known(r, Q(5, 2))


def label(x, y, s, align=""):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{\makebox(0,0)[{align}]{{{s}}}}}%")


def line(color, points, width=1.3):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points)+"}%")


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(433,190)%""")
label(22, 181, r"\textbf{Cost of hidden retention}", "l")
label(248, 181, r"\textbf{Cost of prepayment}", "l")
label(22, 166, "Late purchase in both cases", "l")
for x, col, desc in [(248, "rust", "Known"), (329, "teal", "Hidden")]:
    line(col, [(x,166),(x+10,166)], 1.6)
    label(x+14, 166, desc, "l")
for i in range(5):
    for start in (22, 248):
        line("grid", [(start,31+i*29),(start+176,31+i*29)], .55)
        label(start+i*44, 18, f"{i/4:g}")
    label(17, 31+i*29, f"{i*.75:g}", "r")
    label(243, 31+i*29, f"{i/10:g}", "r")
for start in (22, 248):
    label(start+88, 4, r"True retention $\rho$")
rs = [Q(i, 160) for i in range(161)]
for row in (late, prepaid):
    rs.extend(Q(row["left"])*ratio for ratio in (1, Q(32, 25)))
rs.sort()
constant = excess(prepaid, 0)-excess(late, 0)
assert all(excess(prepaid, r)-excess(late, r) == constant for r in rs)
assert yleft(0) == yleft(1)
line("teal", [(22+176*r,31+Q(116,3)*yleft(r)) for r in rs])
line("rust", [(248+176*r,31+290*yright(r)) for r in rs])
line("teal", [(248,31+290*constant),(424,31+290*constant)])
label(110, 131, "2.79161 at both ends")
label(291, 58, "0.06346")
label(383, 139, "0.34766")
print(r"\end{picture}\endgroup")
