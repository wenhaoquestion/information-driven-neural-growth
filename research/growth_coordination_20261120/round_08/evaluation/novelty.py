"""Check whether an interaction enlarges the route's span on feasible predicate inputs."""
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import product

import numpy as np

from features import FEATURE_NAMES, LAG_THRESHOLDS, feature_bits


TOL=1e-8


def route_of(tree,bits):
    route=0
    while isinstance(tree.nodes[route],tuple):
        feature,left=tree.nodes[route]
        route=left+bits[feature]
    return int(route)


def feasible_inputs(tree):
    rows=defaultdict(list)
    for month,dayclass in product(range(1,13),(0,5,6)):
        date=datetime(2024,month,1)
        while date.weekday()!=dayclass:
            date+=timedelta(days=1)
        for hour,lag in product(range(24),(None,0,*LAG_THRESHOLDS)):
            bits=feature_bits(date.replace(hour=hour),dayclass==0,lag)
            rows[route_of(tree,bits)].append(bits)
    assert sum(map(len,rows.values()))==7776
    return {r:2*np.asarray(x,dtype=float)-1 for r,x in rows.items()}


def check_rosters(grid,selected):
    routes={}
    for key,pairs in selected.items():
        signs=grid[int(key)]
        design=np.column_stack((np.ones(len(signs)),signs))
        rank=int(np.linalg.matrix_rank(design,tol=TOL))
        original_rank=rank
        additions=[]
        for i,j in pairs:
            term=signs[:,i]*signs[:,j]
            coefficients=np.linalg.lstsq(design,term,rcond=1e-12)[0]
            residual=float(np.max(np.abs(term-design@coefficients)))
            design=np.column_stack((design,term))
            new_rank=int(np.linalg.matrix_rank(design,tol=TOL))
            if (new_rank>rank)!=(residual>TOL):
                raise ArithmeticError("rank and residual checks disagree")
            additions.append({"pair":[i,j],"names":[FEATURE_NAMES[i],FEATURE_NAMES[j]],
                              "rank_increase":new_rank-rank,"max_abs_projection_residual":residual})
            rank=new_rank
        routes[key]={"feasible_inputs":len(signs),"main_rank":original_rank,"final_rank":rank,"terms":additions}
    return {"grid_states":sum(len(v) for v in grid.values()),"absolute_rank_tolerance":TOL,
            "roster_terms":sum(len(v["terms"]) for v in routes.values()),
            "independent_directions_added":sum(v["final_rank"]-v["main_rank"] for v in routes.values()),
            "routes":routes}
