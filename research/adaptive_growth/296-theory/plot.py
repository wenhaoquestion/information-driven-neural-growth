"""Render two complete negative-product decisions from the published table."""
import csv
from pathlib import Path


def label(x, y, text, style="ink", align="l"):
    print(r"\put(%d,%d){\makebox(0,0)[%s]{\sffamily\color{%s}%s}}%%"
          % (x, y, align, style, text))


def digit(x, y, number):
    color = ("ink", "teal", "rust")[number]
    print(r"\put(%d,%d){\color{%s}\rule{15pt}{13pt}}%%" % (x-7, y-6, color))
    label(x, y, r"\textbf{%d}" % number, "white", "c")


with Path(__file__).with_name("plans.csv").open() as file:
    plans = list(csv.DictReader(file))

print(r"\begingroup\setlength{\unitlength}{1pt}\footnotesize\begin{picture}(432,317)%")
for flag, title, top in [(0, "No warning", 307), (1, "Warning", 142)]:
    plan = max((p for p in plans if int(p["flag"]) == flag), key=lambda p: int(p["weight"]))
    parts = plan["negative"].split("/")
    label(0, top, r"\textbf{%s} \quad Buy %d replies" % (title, len(parts)-1))
    label(2, top-20, "First ones")
    label(62, top-20, "Buy more")
    label(129, top, "Ones in the final batch")
    for k in range(13):
        label(136+20*k, top-20, str(k), align="c")
    for j, part in enumerate(parts):
        y = top-39-17*j
        assert len(part) <= 13
        label(21, y, str(j), align="c")
        label(81, y, str(len(part)-1), align="c")
        for k, d in enumerate(part):
            digit(136+20*k, y, int(d))
    for j in range(3):
        x = 11+145*j
        y = top-52-17*len(parts)
        v = int(plan["shift"+str(j)])
        digit(x, y, j)
        label(x+13, y, ("%s $%+.4f$" % ("Both" if v < 0 else "Single", v/10000)))
print(r"\end{picture}\endgroup")
