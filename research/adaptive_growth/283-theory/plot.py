"""Draw two slices using the exact ceilings in slice.csv."""
import csv
from pathlib import Path

with Path(__file__).with_name("slice.csv").open() as f:
    rows = list(csv.reader(f))[1:]


def line(col, x, y, xx, yy, width=.5):
    print(r"{\color{%s}\linethickness{%gpt}\Line(%.3f,%.3f)(%.3f,%.3f)}%%"
          % (col, width, x, y, xx, yy))


def label(col, x, y, s, where="c"):
    print(r"\put(%g,%g){\makebox(0,0)[%s]{\sffamily\color{%s}%s}}%%" % (x, y, where, col, s))


print(r"\begingroup\setlength{\unitlength}{1pt}\footnotesize\begin{picture}(434,184)%")
for flag in range(2):
    origin = 22+220*flag
    label("ink", origin, 175, [r"\textbf{A\ \ No warning}", r"\textbf{B\ \ Warning}"][flag], "l")
    for tick in range(4, 15, 2):
        y = 37+11*(tick-4)
        line("ink" if tick == 10 else "grid", origin, y, origin+178, y, .8 if tick == 10 else .45)
        label("ink", origin-4, y, tick, "r")
    for i in range(5):
        label("ink", origin+44.5*i, 25, "%g" % (.04*i))
    for name, color in (("previous", "rust"), ("current", "teal")):
        points = [(origin+178*int(q)/160, 37+11*(int(z)/1000-4))
                  for test, f, q, z in rows if int(f) == flag and test == name]
        assert len(points) == 41
        for (x, y), (xx, yy) in zip(points, points[1:]):
            line(color, x, y, xx, yy, 1.55)
for x, col, desc in [(47, "rust", "Previous test"), (177, "teal", "Current test"), (303, "ink", "Record fee")]:
    line(col, x, 5, x+15, 5, .8 if col == "ink" else 1.55)
    label(col, x+20, 5, desc, "l")
print(r"\end{picture}\endgroup")
