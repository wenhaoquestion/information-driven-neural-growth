"""Compare price boundaries and the conditional audits using the saved certificate."""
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
\setlength{\unitlength}{1pt}\begin{picture}(435,185)%""")
label(1, 175, r"\textbf{A. Audit price cutoff}", "l")
label(231, 175, r"\textbf{B. Audit after purchase}", "l")
for start, entries in ((25, ("Refit", "Fixed fits")), (260, ("Clear", "Warning"))):
    for j, entry in enumerate(entries):
        x = start+80*j
        line(("teal", "rust")[j], [(x, 155), (x+12, 155)], 4)
        label(x+16, 155, entry, "l")
    for k in range(5):
        y = 23+k*25
        line("ink" if not k else "grid", [(start+3, y), (start+165, y)], .55)
        tick = str(20*k)+r"\%" if start == 260 else f"{k*.02:.2f}"
        label(start-2, y, tick, "r")
for i, name in enumerate(("all", "select")):
    x, y = 69+80*i, 304+80*i
    label(x, 8, ("Every pair", "Selective")[i])
    label(y, 8, ("Agree", "Disagree")[i])
    for j, color in enumerate(("teal", "rust")):
        p = values[("fixed_" if j else "")+name, "price"]
        rate = values["select", ("minus" if i else "plus")+str(j)]
        for pos, top, text in ((x, 23+1250*p, f"{p:.3f}"),
                               (y, 23+125*rate, f"{100*rate:.1f}"+r"\%")):
            c = pos+32*j-16
            line(color, [(c, 23), (c, top)], 17)
            label(c, top+(17 if pos == y and not i else 8), text)
print(r"\end{picture}\endgroup")
