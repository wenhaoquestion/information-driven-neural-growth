"""Plot certified error thresholds alongside the two minimum TV formulas."""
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
\setlength{\unitlength}{1pt}\begin{picture}(435,184)%""")
label(0, 175, r"\textbf{A. Minimum verified TV / $d$}", "l")
label(222, 175, r"\textbf{B. Paid cutoff, targeted errors}", "l")
for j, name in enumerate(("Independent", "Targeted")):
    x = 12+103*j
    line(("ink", "rust")[j], [(x, 153), (x+12, 153)], 2)
    label(x+16, 153, name, "l")
for i in range(5):
    y = 34+24*i
    line("grid" if i else "ink", [(25, y), (200, y)], .6)
    label(21, y, f"{i*.25:.2f}", "r")
    label(25+175*i/4, 22, f"{i*.25:g}"+r"\%")
label(113, 5, "Audit error")
line("ink", [(25+175*j/50, 34+96*(1-2*j/5000)/(1-j/5000)) for j in range(51)], 1.8)
line("rust", [(25, 130), (25+175*100/128, 34), (200, 34)], 1.8)
label(325, 153, r"Both fees 0.01")
for x in (295, 355, 415):
    line("grid", [(x, 34), (x, 133)], .6)
    label(x, 22, f"{(x-295)/600:g}"+r"\%")
for j, (mode, name) in enumerate((("full", "Full"), ("hidden", "Hidden"), ("fixed", "Fixed fits"))):
    y = 119-33*j
    e = values[mode, "error"]
    label(232, y, name, "l")
    line("teal", [(295, y), (295+60000*e, y)], 8)
    label(296+30000*e, y+12, f"{100*e:.5f}"+r"\%")
label(354, 5, "Audit error")
print(r"\end{picture}\endgroup")
