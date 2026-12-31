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


with (Path(__file__).resolve().parents[1]/"198-theory"/"certificate.csv").open() as f:
    prior = {(m, k): float((Q(a)+Q(b))/2) for m, k, a, b in list(csv.reader(f))[1:]}

print(r"""\begingroup\sffamily\small\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(435,160)%""")
label(1, 152, r"\textbf{Audit fee at which strict gain ends}", "l")
start = 111
for tick in range(5):
    x = start+65*tick
    line("grid", [(x, 20), (x, 133)], .65)
    label(x, 8, f"{.02*tick:.2f}")
for i, (name, price) in enumerate((
        ("Mandatory", prior["all", "price"]),
        ("Fixed fits", values["fixed", "price"]),
        ("Hidden warning", values["hidden", "price"]),
        ("Advance", values["advance", "price"]),
        ("After delivery", prior["select", "price"]))):
    y = 127-25*i
    label(1, y, name, "l")
    x = start+3250*price
    line("teal" if i in (1, 2, 3) else "ink", [(start, y), (x, y)], 9)
    label(x+5, y, f"{price:.6f}", "l")
line("rust", [(start+32.5, 20), (start+32.5, 134)], 1.3)
label(428, 152, r"\color{rust}Reference fee 0.01", "r")
print(r"\end{picture}\endgroup")
