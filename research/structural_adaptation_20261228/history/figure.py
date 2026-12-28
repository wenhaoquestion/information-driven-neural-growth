"""Emit a LaTeX vector plot from all matched-budget comparisons."""
import csv

with open("contrasts.csv") as source:
    data = {(r["law"], r["contrast"], r["metric"]): r for r in csv.DictReader(source)}


def x(value):
    return 287 + 2650 * value


print(r"\setlength{\unitlength}{1pt}\begin{picture}(407,149)\footnotesize")
for i in range(-8, 3, 2):
    p = x(i / 100)
    color = "black!60" if i == 0 else "black!16"
    print(rf"\put({p},18){{\color{{{color}}}\line(0,1){{115}}}}")
    print(rf"\put({p},9){{\makebox(0,0){{\({i/100:.2f}\)}}}}")
for p, label, color in ((171, "Prediction error", "blueink"), (274, "Total bill", "rust")):
    print(rf"\put({p},143){{\color{{{color}}}\makebox(0,0)[l]{{\bfseries {label}}}}}")
for j, law in enumerate(("drift", "rapid")):
    for i, b in enumerate((0, 1, 4)):
        y = 125 - 18 * i - 60 * j
        label = (law.capitalize() if i == 0 else "")
        print(rf"\put(0,{y}){{\makebox(0,0)[l]{{\bfseries {label}}}}}")
        print(rf"\put(54,{y}){{\makebox(0,0)[r]{{\(b{{=}}{b}\)}}}}")
        for metric, dy, color in (("mse", 3, "blueink"), ("bill", -3, "rust")):
            r = data[law, f"A{b}-W{b}", metric]
            lo, mid, hi = (x(float(r[key])) for key in ("low", "mean", "high"))
            assert x(-.09) < lo < mid < hi < x(.03)
            print(rf"\put({lo:.3f},{y+dy}){{\color{{{color}}}\linethickness{{1pt}}\line(1,0){{{hi-lo:.3f}}}}}")
            print(rf"\put({mid:.3f},{y+dy}){{\color{{{color}}}\circle*{{4.2}}}}")
        print(rf"\put(403,{y}){{\makebox(0,0)[r]{{\color{{rust}}\({float(r['mean']):+.4f}\)}}}}")
print(r"\end{picture}")
