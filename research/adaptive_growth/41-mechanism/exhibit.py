"""Render the certified price intervals and model bills in the LaTeX note."""
import json
from pathlib import Path

data = json.loads(Path('results.json').read_text())


def put(x, y, item):
    print(rf'\put({x:.3f},{y:.3f})' + '{' + item + '}')


def label(x, y, text, align=''):
    put(x, y, r'\makebox(0,0)' + align + '{' + text + '}')


def segment(x, y, width, height, color):
    put(x, y, rf'\color{{{color}}}\rule{{{width:.3f}pt}}{{{height:.3f}pt}}')


print(r'\newcommand{\diagram}{\begin{picture}(435,185)\footnotesize\sffamily')
for tick in range(6):
    y = 29 + 550*tick/20
    label(30, y, f'{tick/20:.2f}', '[r]')
    segment(36, y, 389, 0.45, 'light')
for i in range(0, 101, 10):
    label(36+3.89*i, 17, str(i)+r'\%')
label(230, 3, r'Public probability $p$ of a positive relation')
label(36, 180, r'\textbf{Price per installed gain}', '[l]')
label(425, 180, 'Answer changes count', '[r]')
segment(296, 177, 11, 6, 'teal')
for i, code, l, r in data['count_intervals']:
    assert (code == '21') == (i < 50)
    segment(36+3.89*i-1.25, 29+550*float(l), 2.5,
            550*(float(r)-float(l)), 'teal')
for c in ('0.021', '0.200'):
    y = 29+550*float(c)
    segment(36, y, 389, 1, 'redbrown')
    label(39, y+6, r'\color{redbrown}\bfseries '+c, '[l]')
print(r'\end{picture}}')
print(r'\newcommand{\bills}{\begin{tabular}{llrrrrrr}\toprule')
print(r'$c$ & Design & Buys & MSE & Slots paid & Probe & Route & Total \\')
for price, rows in data['bills'].items():
    print(r'\midrule')
    for idx, name in enumerate(['Two', 'One', 'Skip', 'Early', 'Late']):
        b = rows[name]
        buys = sum(len(k) == 2 for k in b['codes'].split())
        cells = [price if not idx else '', name, str(buys)]
        for field in ['mse', 'capacity', 'diagnostic', 'routing', 'total']:
            cells.append(f"{float(b[field]):.6f}")
        if name == 'Late':
            cells[-1] = r'\textbf{' + cells[-1] + '}'
        print(' & '.join(cells) + r'\\')
print(r'\bottomrule\end{tabular}}')
