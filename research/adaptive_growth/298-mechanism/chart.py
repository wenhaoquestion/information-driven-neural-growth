"""Show only the 17 negative-reply scores from .70 to .86 in the illustration."""
from pathlib import Path
import csv
import sys


def draw():
    yield r'\setlength{\unitlength}{1pt}\begin{picture}(420,119)'
    for y,t in [(11,'$-.2$'),(31,'$0$'),(71,'$.4$'),(111,'$.8$')]:
        yield fr'\put(0,{y}){{\makebox(24,0)[r]{{{t}}}}}'
        yield fr'\put(28,{y}){{\color{{grid}}\rule{{391pt}}{{.6pt}}}}'
    with open('illustration.csv') as f:
        for r in csv.DictReader(f):
            i = int(r['i'])
            if 70<=i<=86:
                x = 39+23*(i-70)
                if i%2==0:
                    yield fr'\put({x},1){{\makebox(0,0){{.{i}}}}}'
                for col,color,dx in [('selective','rust',-8),('mix','teal',0)]:
                    h = 100*float(r[col])
                    y = 31+min(h,0)
                    yield fr'\put({x+dx},{y:.3f}){{\color{{{color}}}\rule{{7pt}}{{{abs(h):.3f}pt}}}}'
    yield r'\end{picture}'


if __name__=='__main__':
    (Path(sys.argv[1])/'chart.tex').write_text('\n'.join(draw())+'\n')
