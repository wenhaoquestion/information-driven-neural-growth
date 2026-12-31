"""Generate the figure from the finite checks and certified upper bounds."""
from pathlib import Path
import csv

root = Path(__file__).resolve().parent
prices = list(csv.reader((root/"upper.csv").open()))[1:]
samples = [s.split() for s in (root/"verification.txt").read_text().splitlines()
           if s.startswith(("fixed -1 ", "fixed 1 "))]


def line(col, x, y, xx, yy, width=.5):
    print(r"{\color{%s}\linethickness{%gpt}\Line(%.3f,%.3f)(%.3f,%.3f)}"
          % (col, width, x, y, xx, yy))


def label(col, x, y, s, where="c"):
    print(r"\put(%g,%g){\makebox(0,0)[%s]{\sffamily\color{%s}%s}}" % (x, y, where, col, s))


print(r"\begingroup\setlength{\unitlength}{1pt}\footnotesize\begin{picture}(434,175)")
label("ink", 0, 166, r"\textbf{A\ \ Before the record fee}", "l")
label("ink", 230, 166, r"\textbf{B\ \ Fixed predictors, cap 16}", "l")
label("ink", 0, 150, "Upper bound in thousandths", "l")
label("ink", 230, 150, "Mean replies after delivery", "l")
for j in range(6):
    y = 36+19*j
    line("grid" if j < 5 else "ink", 21, y, 198, y, 1 if j == 5 else .5)
    label("ink", 16, y, 2*j, "r")
for j in range(4):
    y = 36+30*j
    line("grid", 246, y, 431, y)
    label("ink", 241, y, 2*j, "r")
for i, (mode, flag, price, fee) in enumerate(prices):
    assert int(fee) == 10000
    x = 50+58*(i//2)
    if not int(flag):
        label("ink", x, 24, {"cap4": "Cap 4", "cap6": "Cap 6", "batch": "Batch"}[mode])
    x += 7 if int(flag) else -7
    line("rust" if int(flag) else "teal", x, 36, x, 36+.0095*int(price), 9)
for i, (name, sign, t, prob, n) in enumerate(samples):
    x = 261+31*(i % 6)
    if int(sign) < 0:
        label("ink", x, 24, "%.2g" % float(t))
        line("teal", x-3, 36, x-3, 36+15*float(n), 4)
    else:
        line("rust", x+3, 36, x+3, 36+15*float(n), 4)
for x, a, b in [(29, "No warning", "Warning"), (250, "Negative", "Positive")]:
    for k, (c, text) in enumerate([("teal", a), ("rust", b)]):
        p = x+90*k
        line(c, p, 5, p+9, 5, 3)
        label(c, p+14, 5, text, "l")
print(r"\end{picture}\endgroup")
