"""Draw the registered family from check.py output with LaTeX picture primitives."""
from fractions import Fraction as Q
import json
import sys


data = json.load(sys.stdin)
price = Q(data["price"])
rows = [list(map(Q, row)) for row in data["witness"]["curve"]]


def x(t):
    return 170 + 1200 * float(t)


def y(gain):
    return 103 + 1800 * float(gain)


def label(a, b, align, text):
    print(rf"\put({a:.2f},{b:.2f}){{\makebox(0,0)[{align}]{{{text}}}}}")


print(r"""\begingroup\sffamily\footnotesize
\setlength{\unitlength}{1pt}
\begin{picture}(380,178)
\definecolor{grid}{HTML}{D8E1E6}
\definecolor{teal}{HTML}{00655F}
\definecolor{rust}{HTML}{AD460C}
\definecolor{ink}{HTML}{293850}
\color{ink}""")
label(30, 169, "l", r"Net gain $\times\,1000$")
for tick in range(-30, 31, 10):
    v = y(tick/1000)
    print(rf"{{\color{{grid}}\put(30,{v}){{\line(1,0){{280}}}}}}")
    label(24, v, "r", f"${tick}$")
for tick in (-10, 0, 10):
    h = x(Q(tick, 120))
    print(rf"{{\color{{grid}}\put({h},35){{\line(0,1){{122}}}}}}")
    label(h, 25, "", rf"${tick//10}/12$" if tick else "$0$")
label(170, 9, "", r"Hidden offset $t$ in positive label mass")
for k, name, color in [(1, "1", "ink"), (2, "2", "teal"), ("inf", r"\infty", "rust")]:
    col = data["sizes"].index(k) + 1
    points = [(x(row[0]), y(row[col]-price)) for row in rows]
    print(rf"{{\color{{{color}}}\linethickness{{1.15pt}}")
    print(r"\polyline" + "".join(f"({a:.2f},{b:.2f})" for a, b in points))
    for index in (4, 24):
        a, b = points[index]
        print(rf"\put({a:.2f},{b:.2f}){{\circle*{{4}}}}")
    label(318, points[-1][1] + (5 if k == "inf" else -5 if k == 2 else 0),
          "l", rf"$k={name}$")
    print("}")
print(r"\end{picture}\endgroup")
