"""Expected number of replies after delivery under the cap-14 policy."""
import csv
from math import comb
from pathlib import Path

with Path(__file__).with_name("buy.csv").open() as f:
    rows = [tuple(map(int, r[1:])) for r in list(csv.reader(f))[1:] if r[0] == "14"]


def mean(flag, sign, t):
    paid = count = 0
    for f, s, a, j, l, w in rows:
        if (f, s) == (flag, sign):
            p = w*comb(a, j)*t**j*(1-t)**(a-j)
            paid += p
            count += p*(a+l)
    return count/paid


def line(col, x, y, xx, yy, width=.5):
    print(r"{\color{%s}\linethickness{%gpt}\Line(%.3f,%.3f)(%.3f,%.3f)}"
          % (col, width, x, y, xx, yy))


def label(col, x, y, s, where="c"):
    print(r"\put(%g,%g){\makebox(0,0)[%s]{\sffamily\color{%s}%s}}" % (x, y, where, col, s))


print(r"\begingroup\setlength{\unitlength}{1pt}\footnotesize\begin{picture}(434,175)")
for i, sign in enumerate((-1, 1)):
    x0 = 20+224*i
    label("ink", x0, 164, [r"\textbf{A\ \ Disagreeing votes}",
                           r"\textbf{B\ \ Agreeing votes}"][i], "l")
    for n in range(0, 9, 2):
        y = 33+13*n
        label("ink", x0-6, y, n, "r")
        for off in (0, 99):
            line("grid", x0+off, y, x0+off+78, y)
    for changed in (0, 1):
        start = x0+99*changed
        label("ink", start+39, 147, ("Intact", "Changed")[changed])
        for j in (0, 1, 2):
            label("ink", start+j*39, 22, ("%g" % (.75*changed+.125*j)))
        for f, color in enumerate(("teal", "rust")):
            points = [(start+78*h/48, 33+13*mean(f, sign, .75*changed+h/192))
                      for h in range(49)]
            print(r"{\color{%s}\linethickness{1.4pt}\polyline" % color)
            for x, y in points:
                print("(%.3f,%.3f)%%" % (x, y))
            print("}")
for x, color, name in [(125, "teal", "No warning"), (229, "rust", "Warning")]:
    line(color, x, 4, x+14, 4, 1.8)
    label(color, x+19, 4, name, "l")
print(r"\end{picture}\endgroup")
