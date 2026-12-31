"""Emit a vector plot of the computed bounds and the break-even fee."""
import csv
import sys

with open(sys.argv[1]) as stream:
    rows=list(csv.DictReader(stream))
assert [int(r['k']) for r in rows]==list(range(19))
print(r'\begin{picture}(450,187)')
for val in (0,.5,1,1.5,2):
    y=29+69*val
    print(r'\put(27,%.2f){\color{%s}\rule{408pt}{%.2fpt}}'%
          (y,'ink' if val==1 else 'grid',1 if val==1 else .4))
    print(r'\put(21,%.2f){\makebox(0,0)[r]{\footnotesize $%g$}}'%(y,val))
for r in rows:
    k=int(r['k'])
    x=34+22*k
    a,b=(float(r[t+'_micro']) for t in ('lower','upper'))
    assert a<=b
    color='teal' if a>1 else 'rust' if b<=1 else 'gray'
    y=29+69*a
    print(r'\put(%d,%.3f){\color{%s}\rule{2pt}{%.3fpt}}'%(x-1,y,color,(b-a)*69))
    for h in [a,b]:
        print(r'\put(%d,%.3f){\color{%s}\rule{10pt}{2pt}}'%(x-5,28+h*69,color))
    print(r'\put(%d,13){\makebox(0,0){\footnotesize $%d$}}'%(x,k))
print(r'\end{picture}')
