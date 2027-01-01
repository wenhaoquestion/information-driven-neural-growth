"""Band savings at the frozen Gate example, one mark per score."""
from pathlib import Path
import sys
from events285 import read

panel = read('scores.csv')
x,y = (panel[panel['mode']==s] for s in ('never','selective'))
assert (x['score']==y['score']).all()
with (Path(sys.argv[1])/'bars.tex').open('w') as f:
    for i in range(60,70):
        gain = (x['half'][i-1]-y['half'][i-1])*1e6
        assert 0<gain<18
        print(rf'$.{i}$ & {{\color{{teal}}\rule{{{10*gain:.3f}pt}}{{6pt}}}} & {gain:.3f} & {100*y["query"][i-1]:.2f}\% \\',file=f)
    print(r'\bottomrule',file=f)
