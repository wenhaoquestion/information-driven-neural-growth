"""Create the paper's vector figure from saved exact costs. Display rounding only."""
import json
from fractions import Fraction as F
from pathlib import Path

data = json.loads(Path(__file__).with_name("results.json").read_text())
rows = [r for r in data["cases"] if r["K"] == 3 and r["q"] == "1/4"]


def emit(x, y, body):
    print(rf"\put({float(x):.3f},{float(y):.3f}){{{body}}}")


def label(x, y, value, anchor=""):
    emit(x, y, rf"\makebox(0,0)[{anchor}]{{{value}}}")


def xy(c, gain):
    return 32 + 77*c, 26 + 32*gain


print(r"""% Generated from results.json by plot.py
\begingroup\small\setlength{\unitlength}{1pt}
\begin{picture}(366,151)""")
for value in range(4):
    x, y = xy(0, value)
    label(x-7, y, value, "r")
    emit(x, y, r"\color{black!28}\line(1,0){308}")
for price in range(5):
    x, y = xy(price, 0)
    emit(x, y, r"\line(0,-1){3}")
    label(x, y-10, price)
label(32, 143, r"\textbf{Saving against the best fixed permutation}", "l")
label(186, 3, r"Price per changed input $c$")
ref = F(rows[0]["fixed"]) - F(rows[0]["union_at_one"])
emit(*xy(0, ref), r"\color{orange!70!black}\linethickness{1pt}\line(1,0){308}")
label(337, 73, r"\color{orange!70!black}Fixed union, $u=1$", "r")
label(337, 105, r"\color{ocean}Paid rewiring", "r")
print(r"\color{ocean}\linethickness{1.2pt}")
last = None
for row in rows:
    x, y = xy(F(row["c"]), F(row["saving"]))
    emit(x, y, r"\circle*{5}")
    if last:
        a, b = last
        print(r"\qbezier(%.3f,%.3f)(%.3f,%.3f)(%.3f,%.3f)" %
              (a, b, (a+x)/2, (b+y)/2, x, y))
    last = (x, y)
print(r"""\end{picture}
\endgroup""")
