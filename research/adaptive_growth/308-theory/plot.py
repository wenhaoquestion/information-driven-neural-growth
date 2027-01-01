"""Purchase rates with the same unconditional menu masses."""
from collections import Counter
from pathlib import Path
import csv

root = Path(__file__).resolve().parent
weight = Counter()
with (root/"trees.csv").open() as file:
    for row in csv.DictReader(file):
        weight[row["menu"]] += int(row["weight"])
mapping = {}
with (root/"menus.csv").open() as file:
    for row in csv.DictReader(file):
        for symbol in row["patterns"].split("/"):
            mapping[int(row["warning"]), int(symbol, 2)] = row["menu"]


def label(x, y, text, color="ink", align="l"):
    print(r"\put(%g,%g){\makebox(0,0)[%s]{\sffamily\color{%s}%s}}%%"
          % (x, y, align, color, text))


def box(x, y, width, height, color):
    print(r"\put(%g,%g){\color{%s}\rule{%gpt}{%gpt}}%%" % (x, y, color, width, height))


print(r"\begingroup\setlength{\unitlength}{1pt}\footnotesize\begin{picture}(438,237)%")
for f in (0, 1):
    y = 209-113*f
    original = "".join(mapping[f, i] for i in range(4))
    alternate = ("ABBC", "DEEE")[f]
    label(1, y+19, [r"\textbf{No warning}", r"\textbf{Warning}"][f])
    for x, title in [(57, "Constant across patterns"), (250, "Selective by pattern")]:
        label(x, y+19, title)
    for i in range(4):
        yy = y-24*i
        label(8, yy, format(i, "02b"))
        for x, symbols, color in ((57, original, "teal"), (250, alternate, "rust")):
            name = symbols[i]
            rate = 4*weight[name]/symbols.count(name)/10**9
            label(x, yy, name, color)
            length = 36*rate
            box(x+14, yy-4, length, 8, color)
            label(x+19+length, yy, "%.3f" % rate)
print(r"\end{picture}\endgroup")
