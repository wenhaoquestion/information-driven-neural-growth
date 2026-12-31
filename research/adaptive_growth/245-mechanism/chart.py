"""One common axis for the base fee and the three ways to add a toll."""
import csv
import sys

with open(sys.argv[1]) as f:
    base,one = list(csv.DictReader(f))[:2]
assert base['toll_micro']=='0' and one['toll_micro']=='1'
print(r'\begin{picture}(453,148)')
for v in [-1,-.5,0,.5,1]:
    x = 280+156*v
    print(r'\put(%g,22){\color{%s}\rule{%.2fpt}{119pt}}' %
          (x,'ink' if v==0 else 'grid',1 if v==0 else .5))
    print(r'\put(%g,10){\makebox(0,0){\footnotesize $%g$}}'%(x,v))
for j,(name,k,r) in enumerate([('Flat fee alone','firing',base),
                                ('Per firing','firing',one),
                                ('Per band visit','band',one),
                                ('Per episode','episode',one)]):
    y = 127-30*j
    lo,hi = [float(r[k+'_'+s]) for s in ('lower','upper')]
    col = 'teal' if lo>0 else 'rust' if hi<0 else 'gray'
    print(r'\put(114,%d){\makebox(0,0)[r]{\small %s}}'%(y,name))
    print(r'\put(%.4f,%d){\color{%s}\rule{%.4fpt}{3pt}}'%
          (280+156*lo,y-1,col,156*(hi-lo)))
    for end in (lo,hi):
        print(r'\put(%.4f,%d){\color{%s}\rule{1.8pt}{11pt}}'%(279.1+156*end,y-5,col))
print(r'\end{picture}')
