"""Two logarithmic interval plots from the box bounds and the tail check."""
import csv
from math import log10
from pathlib import Path


def rows(filename):
    return list(csv.DictReader(Path(__file__).with_name(filename).read_text().splitlines()))


def put(x, y, body):
    print(rf'\put({x:.3f},{y:.3f})'+'{'+body+'}')


def label(x, y, msg, align=''):
    put(x, y, r'\makebox(0,0)'+align+'{'+msg+'}')


def bar(x, y, w, h, color):
    put(x, y, rf'\color{{{color}}}\rule{{{w:.3f}pt}}{{{h:.3f}pt}}')


data = rows('initial.csv')
checks = [r for r in rows('tail.csv') if r['nodes'] == '64' and r['rho']]
print(r'\newcommand{\rare}{\begin{picture}(432,154)\sffamily\footnotesize')
for x, title, policy, field, bottom in [
        (36, 'Saving over Reuse', 'Reuse', 'gap', -10),
        (258, 'Chance of buying', 'Late', 'buy', -8)]:
    label(x+76, 145, r'\bfseries '+title)
    for j in range(6):
        y = 29+20*j
        label(x-6, y, '$10^{'+str(bottom+j)+'}$', '[r]')
        bar(x, y, 155, .55, 'grid')
    for j, item in enumerate(checks):
        rho = item['rho']
        row, = [r for r in data if r['policy'] == policy and r['rho'] == rho]
        u = x+16+j*41
        lo, mid, hi = [29+20*(log10(float(z))-bottom)
                       for z in (row[field+'_low'], item['gain' if field == 'gap' else 'buy'],
                                 row[field+'_high'])]
        assert 29 <= lo <= mid <= hi <= 129
        bar(u-1, lo, 2, hi-lo, 'teal')
        for y in (lo, hi):
            bar(u-7, y-.6, 14, 1.2, 'teal')
        put(u, mid, r'\color{rust}\circle*{4}')
        label(u, 16, f'{float(rho):g}')
    label(x+76, 3, 'Return probability')
print(r'\end{picture}}')
