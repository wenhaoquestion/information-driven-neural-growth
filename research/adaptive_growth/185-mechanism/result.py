"""Keep the pilot and refine only its decisive Sign relaxation."""
import json
import sys
from pathlib import Path
from report import report
from refine import tighten

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
r = report(root)
assert r == json.loads(Path('pilot.json').read_text())
s = r['shared']
lower, leaves = tighten(root)
assert lower >= s['Sign'][0]
s['Sign'][0] = lower
s['Sign_family_lower'][0][1] = lower
s['Score_minus_Sign'][1] = s['Score'][1]-lower
s['Sign_minus_Pair'][0] = lower-s['Pair'][1]
s['refined_boundary_leaves'] = leaves
a, b = s['Score_minus_Sign']
c, d = s['Sign_minus_Pair']
assert min(a, c) > 1.e-6
s['fraction_kept'] = [a/(a+d), b/(b+c)]
for law in (s, r['independent']):
    best, other = sorted(z for row in law['Sign_family_lower'] for z in row)[:2]
    floor = .75*best+.25*other
    law['other_Sign_contents_lower'] = floor
    assert floor > law['Sign'][1]
print(json.dumps(r, indent=2))
