"""Draw a vector plot from the conditional damage bounds at uninspected priors."""
import csv
from fractions import Fraction as F
from pathlib import Path


def put(x, y, body):
    print(rf'\put({x:.3f},{y:.3f})'+'{'+body+'}')


def label(x, y, msg, align=''):
    put(x, y, r'\makebox(0,0)'+align+'{'+msg+'}')


def bar(x, y, w, h, color):
    put(x, y, rf'\color{{{color}}}\rule{{{w:.3f}pt}}{{{h:.3f}pt}}')


def cut(x):
    return 32+772*x


def height(y):
    return 29+578*y


with Path(__file__).with_name('cells.csv').open() as f:
    data = {(int(row['levels']), F(row['prior'])): row for row in csv.DictReader(f)}
print(r'\newcommand{\damage}{\begin{picture}(435,207)\sffamily\footnotesize')
for j in range(6):
    label(cut(j/10), 17, f'{j*10}')
    y = j/20
    label(26, height(y), f'{y:.2f}', '[r]')
    bar(31, height(y), 390, .55, 'grid')
label(226, 3, r'First sign probability $r$ (percent)')
bar(31, height(.199), 390, .95, 'ink')
label(419, height(.199)+7, 'Purchase threshold 0.199', '[r]')
label(419, height(.25)+6, 'Continuous formula on the stored ternary pair', '[r]')
for x, color, title, n, cols in [
        (32, 'teal', 'Three levels', 3, ('pos', 'neg')),
        (155, 'rust', 'Four, same signs', 4, ('pos',)),
        (290, 'blue', 'Four, opposite signs', 4, ('neg',))]:
    bar(x, 198, 11, 2, color)
    label(x+15, 199, title, '[l]')
    for j in range(1, 51):
        row = data[n, F(j, 100)]
        def get(name):
            return sum(float(row[tag+'_'+name]) for tag in cols)
        u = cut(j/100)
        lo = height((2/(n-1))*get('d_lo')/get('p_hi'))
        hi = height((2/(n-1))*get('d_hi')/get('p_lo'))
        assert height(0) < lo <= hi < height(.199)
        bar(u-.7, lo, 1.4, hi-lo, color)
        for v in (lo, hi):
            bar(u-1.7, v-.35, 3.4, .7, color)
print(r'\end{picture}}')
