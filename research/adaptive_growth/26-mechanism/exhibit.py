"""Rebuild the paper's vector panel and primary table from the registered files."""
from fractions import Fraction as F
import json
from pathlib import Path

from policy import FEE, GRID, METHODS, hard_risk, linear_risk, value

root = Path(__file__).resolve().parent
read = lambda name: json.loads((root/name).read_text())
arms = read("evidence/summary.json")["nominal"]["arms"]
cpu = read("evidence/issue_time.json")["nominal"]["cpu_seconds"]
check = read("analytical.json")["18/25"]


def chart():
    def point(i, g):
        return f"({44 + 3.6*i:.2f},{20 + 1440*float(g):.3f})"

    print(r"\setlength{\unitlength}{1pt}\begin{picture}(420,147)\footnotesize")
    for i in range(0, 101, 20):
        print(rf"\put({44+3.6*i},9){{\makebox(0,0){{{i}\%}}}}")
    for j in range(0, 7, 2):
        y = 20 + 14.4*j
        print(rf"\put(36,{y}){{\makebox(0,0)[r]{{{j/100:.2f}}}}}")
        tone = "ink" if j == 2 else "light"
        print(rf"\put(44,{y}){{\color{{{tone}}}\line(1,0){{360}}}}")
    for name, curve, color, offset in (("hard", hard_risk, "teal", 55),
                                        ("linear", linear_risk, "clay", 180)):
        gross = [value(curve, p, F(18, 25)) for p in GRID]
        assert [i for i,g in enumerate(gross, 1) if g>FEE] == check[name]["buy_percentiles"]
        print(rf"\put({offset},136){{\color{{{color}}}\linethickness{{2pt}}\line(1,0){{12}}}}")
        print(rf"\put({offset+17},136){{\makebox(0,0)[l]{{\textsf{{{name}}}}}}}")
        print(rf"{{\color{{{color}}}\linethickness{{1.25pt}}")
        for i, (a,b) in enumerate(zip(gross,gross[1:]), 1):
            print(r"\qbezier"+point(i,a)+point(i+0.5,(a+b)/2)+point(i+1,b))
        print("}")
    print(r"\put(300,136){\color{ink}\line(1,0){12}}\put(317,136){\makebox(0,0)[l]{fee}}")
    print(r"\end{picture}")


def table():
    print(r"\begin{tabular}{lrrrrrrr}\toprule")
    print(r"Policy & Buys & Gains & CPU & MSE & $J$ & $\Delta J$ & $3$ SE\\\midrule")
    for key in METHODS:
        if key in ("ridge", "linear", "bayes_skip", "project_skip"):
            print(r"\midrule")
        a = arms[key]
        label = key.replace("_", r"\_")
        print(rf"\texttt{{{label}}} & {a['purchases']:.1f} & {a['gains']:.1f} & "
              rf"{cpu[key]*1000:.2f} & {a['mse']:.4f} & {a['price']:.4f} & "
              rf"{a['paid']['mean']:+.4f} & {3*a['paid']['se']:.4f}\\")
    print(r"\bottomrule\end{tabular}")


if __name__ == "__main__":
    print(r"\newcommand{\valuechart}{%")
    chart()
    print(r"}\newcommand{\resulttable}{%")
    table()
    print("}")
