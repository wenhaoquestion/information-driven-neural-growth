"""Exhaust the R24 offset grid on each three-corner Boolean domain, in eighth-logit units."""
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID = (-12,-8,-4,-2,-1,0,1,2,4,8,12)
CORNERS = ((0,0),(0,1),(1,0),(1,1))
SIGNS = (1,-1,-1,1)


def run():
    rows = []
    for absent in range(4):
        present = [i for i in range(4) if i != absent]
        slab = dict(affine_completion_on_grid=0, affine_coefficients_on_grid=0, identifiable_interaction_tables=0)
        limits = []
        for vals in product(GRID,repeat=3):
            d = [0]*4
            for i,v in zip(present,vals):
                d[i]=v
            # A four-cell affine table has zero mixed second difference.
            d[absent] = -SIGNS[absent]*sum(SIGNS[i]*d[i] for i in present)
            alpha, beta, gamma = d[0],d[2]-d[0],d[1]-d[0]
            assert all(d[j]==alpha+beta*x+gamma*z for j,(x,z) in enumerate(CORNERS))
            assert all(d[j]==v for j,v in zip(present,vals))
            slab['affine_completion_on_grid'] += int(d[absent] in GRID)
            slab['affine_coefficients_on_grid'] += int(all(v in GRID for v in (alpha,beta,gamma)))
            alternatives = {SIGNS[absent]*(offset-d[absent]) for offset in GRID}
            assert len(alternatives)==len(GRID) and any(v!=0 for v in alternatives)
            slab['identifiable_interaction_tables'] += int(len(alternatives)==1)
            limits.append(d[absent])
        rows.append(dict(missing_corner=CORNERS[absent],tables=len(GRID)**3,**slab,
                         range_of_unobserved_affine_offsets=[min(limits)/8,max(limits)/8]))
    return dict(units='offsets in natural log odds',tested=4*len(GRID)**3,
                source='All four three-corner domains of the Boolean square and the R24 leaf grid',
                eighth_logit_grid=GRID,domains=rows)


if __name__=='__main__':
    result = run()
    path = HERE/'reachable_affine.json'
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(result['domains'])
