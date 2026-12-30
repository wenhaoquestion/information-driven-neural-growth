"""Vector illustration from saved rational certificates. No search or simulation."""
import csv
from fractions import Fraction as F
from solve import DESIGNS, likelihood, oracle, response, risk_pair

with open("bounds.csv") as f:
    row = next(r for r in csv.DictReader(f) if r["timing"] == "late" and r["target"] == "2")
a, b = F(row["left"]), F(row["right"])
target = (0, 2)


def bayes(d, r):
    l, h = risk_pair(d, "late", r)
    return l*r+h*(1-r)


def rule(r):
    table = {}
    l, h = risk_pair(target, "late", r, table)
    return l-h, {o: response(u, "late")[1:] for o, (_, u) in table.items()}


da, A = rule(a)
db, B = rule(b)
w = -db/(da-db)


def risk(q):
    x = 8*q-4
    return oracle(x)-sum(p*(weight*(P[o][0]+x*P[o][1]))
                         for o, p in likelihood(0, 2, 1, x).items()
                         for weight, P in [(w, A), (1-w, B)])


def label(x, y, text, align=""):
    print(rf"\put({x},{y}){{\makebox(0,0)[{align}]{{{text}}}}}")


def draw(col, points, width=1.15):
    print(rf"{{\color{{{col}}}\linethickness{{{width}pt}}")
    print(r"\polyline"+"".join(f"({float(x):.3f},{float(y):.3f})" for x, y in points))
    print("}%")


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(429,194)""")
label(23, 187, r"\textbf{Minimum average regret}", "l")
label(251, 187, r"\textbf{Regret of the target rule}", "l")
cols = ["rust", "blue", "teal"]
for x, col, title in zip([25, 86, 143], cols, ["8 shifted", "4 + 1", "2 target"]):
    draw(col, [(x, 170), (x+9, 170)], 1.6)
    label(x+13, 170, title, "l")
label(251, 170, "Two target audits, purchase after data", "l")
for i in range(5):
    y = 31+30*i
    draw("grid", [(23, y), (203, y)], 0.5)
    draw("grid", [(251, y), (426, y)], 0.5)
    label(18, y, f"{5+i/2:g}", "r")
    label(246, y, 2*i, "r")
for i in range(4):
    label(23+60*i, 18, f"0.{4+i}")
for i in range(6):
    label(251+35*i, 18, f"${F(i+3,8)}$")
label(113, 3, r"Mass $r$ on low endpoint")
label(338, 3, r"Target mix $q$")
rr = [F(i, 400) for i in range(160, 281)]
xx = lambda r: 23+600*(r-F(2,5))
yy = lambda v: 31+60*(v-5)
draw("ink", [(xx(a),31), (xx(a),151)], .45)
for d, color in zip(DESIGNS, cols):
    curve = [(xx(r), yy(bayes(d, r))) for r in rr]
    assert min(y for _, y in curve) > 31
    draw(color, curve)
    x, y = xx(a), yy(bayes(d,a))
    print(rf"{{\color{{{color}}}\put({float(x):.3f},{float(y):.3f}){{\circle*{{4}}}}}}%")
level = 31+15*F(row["upper"])
draw("ink", [(251, level), (426, level)], .45)
label(338, float(level)+8, r"\small 6.19406")
qs = [F(i, 256) for i in range(96, 257)]
draw("teal", [(251+280*(q-F(3, 8)), 31+15*risk(q)) for q in qs])
for x in (251, 426):
    print(rf"{{\color{{teal}}\put({x},{float(level):.3f}){{\circle*{{4}}}}}}%")
print(r"\end{picture}\endgroup")
