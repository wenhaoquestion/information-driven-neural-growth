"""Draw the three closest omission intervals relative to the same feasible bill."""
from pathlib import Path
from fractions import Fraction as F
import csv
import sys


def emit():
    with open('deletions.csv') as f:
        data = list(csv.DictReader(f))
    yield r'\setlength{\unitlength}{1pt}\begin{picture}(422,103)'
    def x(v):
        return 62+3.7*(v-20)
    for t in range(20,101,10):
        k = x(t)
        yield fr'\put({k},15){{\color{{grid}}\rule{{.5pt}}{{81pt}}}}'
        yield fr'\put({k},7){{\makebox(0,0){{{t}}}}}'
    for j,y,label in [(8,83,'(5,-1)'),(9,55,'(5,1)'),(7,27,'(5,-3)')]:
        row = data[j]
        a,b,c = [float(F(row[field])) for field in ('initial','lower','upper')]
        assert 20<a<b<c<100
        yield fr'\put(0,{y}){{\makebox(51,0)[r]{{\({label}\)}}}}'
        yield fr'\put({x(a):.3f},{y-1}){{\color{{grid}}\rule{{{x(c)-x(a):.3f}pt}}{{2pt}}}}'
        yield fr'\put({x(a)-1:.3f},{y-4}){{\color{{rust}}\rule{{2pt}}{{8pt}}}}'
        yield fr'\put({x(b):.3f},{y-4}){{\color{{teal}}\rule{{{x(c)-x(b):.3f}pt}}{{8pt}}}}'
        yield fr'\put(366,{y}){{\makebox(55,0)[r]{{{b:.1f}--{c:.1f}}}}}'
    yield r'\end{picture}'


if __name__=='__main__':
    (Path(sys.argv[1])/'chart.tex').write_text('\n'.join(emit())+'\n')
