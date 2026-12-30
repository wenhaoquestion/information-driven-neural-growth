"""Generate the conversion plot from the independent integration and the two grids."""
import csv
from math import sqrt
from inputs import HERE


def put(x, y, item):
    print(rf'\put({x:.3f},{y:.3f})'+'{'+item+'}')


def bar(x, y, w, h, color):
    put(x, y, rf'\color{{{color}}}\rule{{{w:.3f}pt}}{{{h:.3f}pt}}')


def label(x, y, msg, anchor=''):
    put(x, y, r'\makebox(0,0)'+anchor+'{'+msg+'}')


def penalty(code):
    x, y = [(1 if k == 'h' else 1/3)/sqrt(2) for k in code]
    return min((x-a)**2+y*y for a in [1/3, 1]) if x >= y else penalty(code[::-1])


with (HERE/'quadrature.csv').open() as f:
    rows = {r['code']: float(r['delta_before_fee']) for r in csv.DictReader(f)
            if r['class'] == 'fixed H' and r['order'] == '24'}
print(r'\newcommand{\comparison}{\begin{picture}(438,190)\sffamily\footnotesize')
origin = 107
for i in range(-1, 7):
    x = origin+50*i
    bar(x, 29, .65, 125, 'ink' if i == 0 else 'grid')
    label(x, 18, f'{i/10:g}')
for j, code in enumerate(['hl', 'lh', 'll', 'hh']):
    y = 136-30*j
    label(42, y, code.upper(), '[r]')
    for z, dy, color in [(rows[code], 2, 'teal'), (penalty(code), -8, 'rust')]:
        bar(origin+500*min(z, 0), y+dy, 500*abs(z), 6, color)
for x, msg, color in [(22, 'Conditional on code', 'teal'), (151, 'Decoded as exact', 'rust')]:
    bar(x, 175, 12, 5, color)
    label(x+17, 177, msg, '[l]')
label(220, 3, 'Change in return MSE on conversion')
label(425, 177, 'Negative values favor conversion', '[r]')
print(r'\end{picture}}')
