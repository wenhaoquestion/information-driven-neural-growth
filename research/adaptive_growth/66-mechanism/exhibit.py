"""Generate both vector panels from the finite file and conditional hulls."""
import csv
from fractions import Fraction as F
from pathlib import Path
from frontier import budget, frontier, mix, segments
from plans import ALL, MID, OUT, average_bill, demand


def put(x, y, item):
    print(rf'\put({x:.3f},{y:.3f})'+'{'+item+'}')


def rule(x, y, w, h, color):
    put(x, y, rf'\color{{{color}}}\rule{{{w:.3f}pt}}{{{h:.3f}pt}}')


def label(x, y, s, loc=''):
    put(x, y, r'\makebox(0,0)'+loc+'{'+s+'}')


def dot(x, y, color, diameter):
    put(x, y, rf'\color{{{color}}}\circle*{{{diameter}}}')


def curve(x, y, u, v, color):
    print(r'{\color{'+color+r'}\linethickness{1pt}'
          +rf'\qbezier({x:.3f},{y:.3f})({(x+u)/2:.3f},{(y+v)/2:.3f})({u:.3f},{v:.3f})'+'}%')


def finite():
    saved = list(csv.DictReader(Path('batch.csv').read_text().splitlines()))
    print(r'\newcommand{\batches}{\begin{picture}(435,175)\footnotesize\sffamily')
    for i in range(5):
        y = 27+28*i
        label(25, y, f'{.6+.3*i:.1f}', '[r]')
        rule(32, y, 391, .6, 'grid')
    rule(32, 27+28*.4/.3, 391, .9, 'ink')
    for x, name, color in [(35, 'Shared regime', 'teal'), (180, 'Independent regimes', 'rust'),
                           (340, 'Premium', 'ink')]:
        rule(x, 164, 12, 2, color)
        label(x+18, 165, name, '[l]')
    for r in saved[15:37]:
        n = int(r['n'])
        x = 38+18*(n-16)
        if n % 2 == 0:
            label(x, 16, str(n))
        for key, color in [('common', 'teal'), ('independent', 'rust')]:
            lo, hi = [27+28*(1000*float(r[key+'_'+b])-.6)/.3 for b in ('lower', 'upper')]
            rule(x-.7, lo, 1.4, hi-lo, color)
            for y in (lo, hi):
                rule(x-3, y-.65, 6, 1.3, color)
            if n == (30 if key == 'common' else 24):
                dot(x, hi, color, 5.5)
    label(224, 2, 'Number of simultaneous installations')
    print(r'\end{picture}}')


def limiting():
    print(r'\newcommand{\profile}{\begin{picture}(435,152)\footnotesize\sffamily')
    for i in range(5):
        label(25, 28+27*i, str(5*i), '[r]')
        rule(32, 28+27*i, 391, .5, 'grid')
    low, high = F(109, 1000), F(125, 1000)

    def x(k):
        return 32+391*float((k-low)/(high-low))

    def y(k):
        cost = (budget(MID, mix(MID, segments(MID), k))['total'] +
                2*budget(OUT, mix(OUT, segments(OUT), k))['total'])/3
        return 28+5.4e6*float(cost-average_bill(ALL))

    for a, b, _, _ in frontier():
        l, r = max(a, low), min(b, high)
        if r > l:
            curve(x(l), y(l), x(r), y(r), 'teal')
    for i in range(109, 126, 2):
        label(x(F(i, 1000)), 17, f'{i/10:.1f}')
    label(222, 3, 'Reserved spares per 100 installations')
    for k, name, color, height in [(demand(OUT), 'Optimum', 'teal', 93),
                                    (demand(ALL), 'Mean on-demand use', 'rust', 119)]:
        dot(x(k), y(k), color, 5)
        rule(x(k)-.3, y(k)+5, .6, height-y(k)-13, color)
        label(x(k), height, r'\color{'+color+r'}\bfseries '+name)
    print(r'\end{picture}}')


if __name__ == '__main__':
    finite()
    limiting()
