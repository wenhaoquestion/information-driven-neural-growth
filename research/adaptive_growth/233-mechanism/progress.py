"""Keep the comparison made after each intermediate integration pass."""
from attempts import series
from pilot import compare
from charges import Data, Path, FEE, flip, micro, sys
from polish import patch
from reference import replace
import json


def table(root):
    d = Data(root)
    common = [tuple(x) for x in json.loads((root/'counts.json').read_text())['common']]
    for step in ('tail','band','prices'):
        if step=='prices':
            replace(d,root/'prices.csv')
        else:
            patch(d,root/(step+'.csv'))
        # Earlier necessary conditions remain valid. Recheck the original
        # surviving set after each change of prices.
        use = [x for x in common if compare(d,x)[0]<=0]
        options = [tuple(max(a,b) for a,b in zip(series(d,x),series(d,flip(x))))
                   for x in use]
        values = [row[6][0] for row in options]
        print(step,len(use),'six-change shortfalls',sum(v<=FEE for v in values),
              'lower',micro(min(values)))


if __name__=='__main__':
    table(Path(sys.argv[1]))
