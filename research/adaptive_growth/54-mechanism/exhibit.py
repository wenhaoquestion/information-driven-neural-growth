"""Build vector plots and bill table from saved csv files."""
import csv
from fractions import Fraction as F
import math
from pathlib import Path
from statistics import NormalDist

from law import ALPHA, C, D, M, ROWS, atoms
from refined import check_law, distribution


def rows(name):
    return {int(r['n']): r for r in csv.DictReader(Path(name).read_text().splitlines())}


first, final = rows('initial.csv'), rows('refined.csv')


def put(x, y, body):
    print(rf'\put({x:.3f},{y:.3f})'+'{'+body+'}')


def line(x, y, w, h, color):
    put(x, y, rf'\color{{{color}}}\rule{{{w:.3f}pt}}{{{h:.3f}pt}}')


def label(x, y, message, loc=''):
    put(x, y, r'\makebox(0,0)'+loc+'{'+message+'}')


def figure():
    print(r'\newcommand{\plotgap}{\begin{picture}(450,183)\sffamily\footnotesize')
    label(27, 176, r'\textbf{Cost gap per installation} $\times\,1000$', '[l]')
    label(311, 176, r'\textbf{Bounds at the switch}', '[l]')
    for t in range(6):
        label(20, 24+24*t, str(t), '[r]')
        line(27, 24+24*t, 225, .6, 'ink' if t == 1 else 'grid')
    for t in (1, 8, 16, 24, 32, 40, 48, 56, 64):
        label(29+3.5*(t-1), 14, str(t))
    label(139, 2, 'Simultaneous installations')
    for i in range(1, 65):
        x = 29+3.5*(i-1)
        for row, field, color in [(first, 'copy_gap', 'rust'), (final, 'upper', 'teal')]:
            put(x, 24+24000*float(row[i][field]), rf'\color{{{color}}}\circle*{{2.4}}')
    for x, color, name in [(30, 'rust', 'Copy'), (90, 'teal', 'Adaptive'), (169, 'ink', 'Premium')]:
        line(x, 159, 10, 2.5, color)
        label(x+14, 160, name, '[l]')
    for j in range(7):
        label(303, 24+20*j, f'{.91+.02*j:.2f}', '[r]')
        line(310, 24+20*j, 131, .6, 'grid')
    line(310, 114, 131, .6, 'ink')
    for i in range(22, 26):
        x = 325 + 34*(i-22)
        label(x, 14, str(i))
        y0, y1 = (24+1000*(1000*float(final[i][k])-.91) for k in ('lower', 'upper'))
        line(x-1, y0, 2, y1-y0, 'teal')
        for y in (y0, y1):
            line(x-5, y-.8, 10, 1.6, 'teal')
        if i == 24:
            put(x+9, 24+1000*(1000*float(first[i]['priority_gap'])-.91),
                r'\color{rust}\circle*{3.4}')
    label(376, 2, 'Batch size')
    label(375, 160, r'\color{rust}Dot at 24 = first rule')
    print(r'\end{picture}}')


def table():
    print(r'\newcommand{\costs}{\begin{tabular}{lrrrrrrr}\toprule')
    print(r'Batch & $K$ & MSE & Clues & Route & Slots & Total & Gap \\ \midrule')
    for i in (1, 7, 23, 24, 25, 64, 512, 4096):
        r = final[i]
        values = [str(i), r['k']]+[f'{float(r[k]):.6f}' for k in
                                     ('mse', 'clues', 'route', 'capacity', 'total')]
        values.append(f"{float(r['upper']):.8f}")
        print(' & '.join(values)+r'\\')
    print(r'\bottomrule\end{tabular}}')


def asymptotic():
    check_law()
    a = C-max(x for x, _ in distribution() if x < C)
    b = min(x for x, _ in distribution() if x > C)-C
    for dist in (distribution(), atoms('bound')):
        assert (C-max(x for x, _ in dist if x < C),
                min(x for x, _ in dist if x > C)-C) == (a, b)
    assert min(abs(x-C) for x, _ in distribution()) > F(1, 5000)
    assert max(r.low for r in ROWS) < M < F(3, 20)
    sigma = math.sqrt(float(ALPHA*(1-ALPHA)))
    z = NormalDist().inv_cdf(float(b/(a+b)))
    print(r'\newcommand{\limitvalue}{%.8f}' % (float(a+b)*sigma*NormalDist().pdf(z)))
    print(r'\newcommand{\quantile}{%.6f}' % z)
    print(r'\newcommand{\tailmass}{%.7f}' %
          (sum(w for x, w in distribution() if x > F(3, 20))/D))


if __name__ == '__main__':
    figure()
    table()
    asymptotic()
