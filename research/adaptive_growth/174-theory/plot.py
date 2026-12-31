"""Build the figure from the rounded certificate and the raw bill reconstruction."""
from verify import Q, P, L, data, price_check, prices, prior, half, service, bounds

row = data()["full"]
atoms = price_check(row, False)
_, groups = prices(atoms)


def real(x):
    return float(x.bounds(11)[0]) if hasattr(x, "bounds") else float(x)


def line(color, points, width=1):
    print(rf"{{\color{{{color}}}\linethickness{{{width}pt}}%")
    print(r"\polyline"+"".join(f"({x:.3f},{y:.3f})" for x, y in points)+"}%")


def label(x, y, text, side=""):
    print(rf"\put({x:.3f},{y:.3f}){{\makebox(0,0)[{side}]{{{text}}}}}%")


def dot(color, x, y):
    print(rf"{{\color{{{color}}}\put({x:.3f},{y:.3f}){{\circle*{{4.5}}}}}}%")


print(r"""\begingroup\sffamily\footnotesize\color{ink}
\setlength{\unitlength}{1pt}\begin{picture}(435,213)%""")
label(4, 204, r"\textbf{A. Test law}", "l")
label(4, 189, r"Posterior shift from $\lambda$ ($\times 10^{-3}$)", "l")
for a in (-10, 0, 10):
    line("grid" if a else "ink", [(28, 104+4.9*a), (183, 104+4.9*a)], .55)
    label(23, 104+4.9*a, f"{a}", "r")
for j, sign in enumerate((1, -1)):
    x = 69+74*j
    for bit, color in enumerate(("teal", "rust")):
        shift = real(groups[bit, sign][1]-L)
        xx = x-10+20*bit
        end = 104+4900*shift
        line(color, [(xx, 104), (xx, end)], 15)
        label(xx, end+(7 if shift > 0 else -7), f"{1000*shift:.1f}")
    label(x, 21, ("Agree", "Disagree")[j])
for j, (text, color) in enumerate((("Clear", "teal"), ("Warning", "rust"))):
    x = 39+71*j
    line(color, [(x, 171), (x+11, 171)], 3)
    label(x+15, 171, text, "l")
label(104, 6, "Nonzero historical votes")

label(217, 204, r"\textbf{B. Protected policy}", "l")
label(217, 189, r"Bill saving at the fair mix ($\times 10^{-3}$)", "l")


def point(x, y):
    return 244+178*real(x), 64+30*real(y)


for y in (-1, 0, 1, 2, 3):
    line("grid" if y else "ink", [point(0, y), point(1, y)], .55)
    label(238, 64+30*y, str(y), "r")
for j in range(5):
    label(point(j/4, 0)[0], 21, f"{j/4:g}")
label(333, 6, "Retention")
for j, (text, color) in enumerate((("No change", "ink"), ("Lower bound", "rust"))):
    x = 242+86*j
    line(color, [(x, 171), (x+11, 171)], 1.7)
    label(x+15, 171, text, "l")
paths = [[], []]
bottom = -1000*row["allowance"]
line("teal", [point(0, bottom), point(1, bottom)], .7)
for r in sorted({Q(i, 100) for i in range(101)} | {row["X"]}):
    vals = bounds(prior.clean(half, r), service(row, Q(1, 10), half, r))
    for path, value in zip(paths, (vals[-1], min(vals))):
        path.append(point(r, 1000*P*value))
line("ink", paths[0], 1.3)
line("rust", paths[1], 1.8)
for idx in (0, -1):
    dot("rust", *paths[1][idx])
dot("teal", *point(row["X"], bottom))
print(r"\end{picture}\endgroup")
