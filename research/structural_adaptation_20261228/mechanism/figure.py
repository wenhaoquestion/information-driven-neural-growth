"""Generate the manuscript's vector interval plot from the registered summary."""
import json
from pathlib import Path

results = json.loads(Path("evidence/summary.json").read_text())["drift"]["results"]


def x(value):
    return 192 + value * 640


print(r"\setlength{\unitlength}{1pt}\begin{picture}(394,119)\footnotesize")
for i in range(-1, 3):
    color = "black" if i == 0 else "gray"
    px = x(i / 10)
    print(rf"\put({px},16){{\color{{{color}}}\line(0,1){{101}}}}")
    print(rf"\put({px},5){{\makebox(0,0){{\({i/10:.1f}\)}}}}")
for j, method in enumerate(("axis", "indexed", "mirror", "dense", "restart", "pair", "mean")):
    y = 110 - j * 14
    info = results[method]["paid"]
    lo, hi, mid = [x(info[k]) for k in ("lower", "upper", "mean")]
    color = "rust" if mid < x(0) else "ocean"
    print(rf"\put(8,{y}){{\makebox(0,0)[l]{{\texttt{{{method}}}}}}}")
    print(rf"\put({lo:.3f},{y}){{\color{{{color}}}\linethickness{{1.1pt}}\line(1,0){{{hi-lo:.3f}}}}}")
    print(rf"\put({mid:.3f},{y}){{\color{{{color}}}\circle*{{5}}}}")
    print(rf"\put(390,{y}){{\makebox(0,0)[r]{{\({info['mean']:+.3f}\)}}}}")
print(r"\end{picture}")
