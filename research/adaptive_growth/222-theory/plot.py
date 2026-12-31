"""Generate one vector figure from the TV bound and the saved interval certificate."""
import csv
from fractions import Fraction as Q
from pathlib import Path

with Path(__file__).with_name("certificate.csv").open() as f:
    values = {(m, k): float((Q(a)+Q(b))/2) for m, k, a, b in list(csv.reader(f))[1:]}


def line(color, points, width=1):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({x:.3f},{y:.3f})" for x, y in points)+"}%")


def label(x, y, text, side=""):
    print(rf"\put({x:.3f},{y:.3f}){{\makebox(0,0)[{side}]{{{text}}}}}%")


print(r"""\begingroup\sffamily\small\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(435,186)%""")
label(0, 178, r"\textbf{A. Minimum verified TV / $d$}", "l")
label(222, 178, r"\textbf{B. Guaranteed gain $\times 10^6$}", "l")
for start, step, ticks in ((23, 10, 5), (245, 3, 5)):
    for i in range(5):
        y = 36+25*i
        line("grid" if i else "ink", [(start, y), (start+175, y)], .55)
        label(start-4, y, f"{i*.25:.2f}" if start == 23 else f"{i*.25:g}", "r")
    for j in range(ticks+1):
        x = start+j*35
        label(x, 25, str(j*step)+r"\%")
    label(start+87, 6, "Audit error")
cut = values["advance", "error"]
x = 23+350*cut
line("rust", [(x, 36), (x, 145)], 1.1)
label(x, 155, r"\color{rust}Paid cutoff")
line("teal", [(23+350*e, 36+100*(1-2*e)/(1-e)) for e in
              [i/200 for i in range(101)]], 1.7)
for mode, color, start, name in (("advance", "teal", 260, "Full"),
                                 ("fixed", "rust", 331, "Fixed fits")):
    k, a = values[mode, "error"], values[mode, "checked"]
    line(color, [(start, 155), (start+11, 155)], 2)
    label(start+14, 155, name, "l")
    # P*tau = 6*epsilon = 0.0006. Rebate in micro-units.
    y = lambda e: 36+600*a*(1-(1-2*k)/(1-2*e))
    points = [(245+175*e/.15, y(e)) for e in [k*j/40 for j in range(41)]]
    line(color, points, 1.7)
    end = points[-1][0]
    line(color, [(end, 33), (end, 39)], 1.2)
print(r"\end{picture}\endgroup")
