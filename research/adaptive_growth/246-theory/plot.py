"""Generate the figure from the exact values saved by the two verifiers."""
from pathlib import Path
import csv
from fractions import Fraction as Q

root = Path(__file__).resolve().parent
a, b = (list(map(Q, line.split()[-5:]))
        for line in (root/"verification.txt").read_text().splitlines()[1:3])
prices = list(csv.reader((root/"prices.csv").open()))[1:]


def line(col, x, y, xx, yy, width=.5):
    print(r"{\color{%s}\linethickness{%gpt}\Line(%.3f,%.3f)(%.3f,%.3f)}"
          % (col, width, x, y, xx, yy))


def label(col, x, y, s, where="c"):
    print(r"\put(%g,%g){\makebox(0,0)[%s]{\sffamily\color{%s}%s}}" % (x, y, where, col, s))


print(r"\begingroup\setlength{\unitlength}{1pt}\footnotesize\begin{picture}(434,175)")
label("ink", 0, 166, r"\textbf{A\ \ Distance for the saved laws}", "l")
label("ink", 228, 166, r"\textbf{B\ \ Gross saving and minimum fee}", "l")
label("ink", 0, 150, "Total variation (percent)", "l")
label("ink", 228, 150, "Service units", "l")
for j in range(5):
    for left, right, s in [(24, 204, str(j/2)), (256, 431, "%.3f" % (.025*j))]:
        y = 35+25*j
        line("grid", left, y, right, y)
        label("ink", left-5, y, s, "r")
for k in range(5):
    x = 39+37*k
    label("ink", x, 24, k)
    for off, value, color in [(-5, a[k], "teal"), (5, b[k], "rust")]:
        if value:
            line(color, x+off, 35, x+off, 35+5000*value, 8)
        else:
            line(color, x+off-4, 35, x+off+4, 35, 1.6)
for j, (lo, hi, fee, c, d) in enumerate(prices):
    x = 269+30*j
    line("teal", x, 35, x, 35+max(int(c), int(d))/1000, 12)
    y = 35+int(fee)/1000
    line("rust", x-8, y, x+8, y, 2)
    label("ink", x, 24, lo if lo == hi else lo+"--"+hi)
label("teal", 10, 7, "Individual pair", "l")
label("rust", 116, 7, "Mixtures", "l")
label("teal", 250, 7, "Upper bound", "l")
label("rust", 350, 7, "Fee", "l")
print(r"\end{picture}\endgroup")
