"""Exact posterior of V1 using three bits already at the odd receiver."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

views = defaultdict(lambda: [0, 0])
for v, z, y, dv, dz, dy in product((0, 1), repeat=6):
    # Z1, reference from the local odd report, reference two sites back.
    k = f"{z ^ dz}{0 if dy else z}{0 if dz else v}"
    views[k][v ^ dv] += 7**((dv, dz, dy).count(0))
result = {k: str(F(b-a, b+a)) for k, (a, b) in sorted(views.items())}
Path('odd.json').write_text(json.dumps(result, indent=2)+'\n')
