"""Warm-router pair dictionaries from the static, fully enumerated predicate domain."""
from collections import Counter
import gc
import hashlib
import importlib.util
from itertools import combinations
import math
from pathlib import Path
import time
import tracemalloc

import numpy as np


PREVIOUS=Path(__file__).resolve().parents[2]/"round_08/evaluation/rank_verification.py"
spec=importlib.util.spec_from_file_location("r8_feasible_grid_exact_rank",PREVIOUS)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)

PAIRS=tuple(combinations(range(45),2))
AXES=((0,23),(23,34),(34,37),(37,45))
TOL=1e-8
BATCH=48
COLUMNS=("lexicographic_pair_id","retained","numerically_ambiguous",
         "max_abs_float_projection_residual","max_abs_exact_integer_additivity_error")


def routers_of(tree):
    if hasattr(tree,"nodes"):
        entries=((r,n) for r,n in enumerate(tree.nodes) if isinstance(n,tuple))
    else:
        entries=tree.items()
    return {int(r):tuple(map(int,split)) for r,split in entries}


def exact_rank(rows):
    """Primitive integer row elimination, used only for one-axis level bases."""
    basis={}
    for row in rows:
        a=list(map(int,row))
        for i in range(len(a)):
            if not a[i]:
                continue
            if i not in basis:
                basis[i]=a
                break
            b=basis[i]
            x,y=b[i],a[i]
            a=[x*v-y*w for v,w in zip(a,b)]
            div=math.gcd(*a)
            if div>1:
                a=[v//div for v in a]
    return len(basis)


def factor_axes(signs):
    """Verify the routed set is precisely a Cartesian product of its four factors."""
    codes=[]
    levels=[]
    for lo,hi in AXES:
        distinct,inverse=np.unique(signs[:,lo:hi],axis=0,return_inverse=True)
        n=len(distinct)
        axis_design=np.column_stack((np.ones(n,dtype=np.int8),distinct))
        if exact_rank(axis_design)!=n:
            raise ArithmeticError("main effects do not span unary functions on a routed factor")
        levels.append(n)
        codes.append(inverse.reshape(-1))
    n=len(signs)
    flat=np.ravel_multi_index(tuple(codes),tuple(levels))
    if math.prod(levels)!=n or len(np.unique(flat))!=n:
        raise ArithmeticError("route failed full Cartesian-product enumeration")
    positions=np.empty(n,dtype=np.intp)
    positions[flat]=np.arange(n)
    # Change one coordinate of the all-zero anchor level tuple.
    anchors=[positions[code*math.prod(levels[i+1:])] for i,code in enumerate(codes)]
    return levels,anchors,int(positions[0])


def route_filter(signs):
    signs=signs.astype(np.int8,copy=False)
    n=len(signs)
    levels,anchors,base=factor_axes(signs)
    exact_main_rank=1+sum(v-1 for v in levels)
    design=np.column_stack((np.ones(n,dtype=np.float64),signs))
    left,sv,_=np.linalg.svd(design,full_matrices=False)
    rank=int((sv>TOL).sum())
    near_rank=bool(np.any((sv>=TOL/10)&(sv<=10*TOL))) or rank!=exact_main_rank
    q=left[:,:rank]
    classes=[]
    chosen=[]
    all_pairs=np.asarray(PAIRS,dtype=np.intp)
    exact_redundant=near=disagreements=0
    for first in range(0,len(PAIRS),BATCH):
        coords=all_pairs[first:first+BATCH]
        product=signs[:,coords[:,0]]*signs[:,coords[:,1]]
        fp=product.astype(np.float64)
        max_residual=np.max(np.abs(fp-q@(q.T@fp)),axis=0)
        # For an additive f, f(x) = sum_g f(anchor with coordinate g=x_g)
        # -3*f(anchor). Conversely this identity directly constructs additive f.
        # All numbers are small integers: the signed residual lies in [-8,8].
        error=product+3*product[base]
        for take in anchors:
            error-=product[take]
        maximum=np.max(np.abs(error),axis=0)
        for offset,(resid,maxerr) in enumerate(zip(max_residual,maximum,strict=True)):
            pair_id=first+offset
            valid=bool(maxerr)
            disagrees=valid!=bool(resid>TOL)
            ambiguous=bool(near_rank or TOL/10<=resid<=10*TOL or disagrees)
            classes.append([pair_id,valid,ambiguous,float(resid),int(maxerr)])
            if valid:
                chosen.append(PAIRS[pair_id])
            exact_redundant+=int(not valid)
            near+=int(ambiguous)
            disagreements+=int(disagrees)
    allowed=np.asarray(chosen,dtype=np.intp).reshape(-1,2)
    allowed.setflags(write=False)
    paid=dict(routed_grid_states=n,signed_grid_coordinates=45*n,main_design_entries=46*n,
              float_svd_matrices=1,float_svd_rows=n,float_svd_columns=46,
              float_projection_blocks=math.ceil(len(PAIRS)/BATCH),pair_columns=990,
              pair_products=n*990,product_operand_reads=2*n*990,
              float_projection_inner_product_terms=2*n*rank*990,
              float_max_residual_entries=n*990,exact_factor_basis_rank_checks=4,
              exact_anchor_combinations=n*990,exact_unary_anchor_lookups=4*n*990,
              exact_redundancies_certified=exact_redundant,retained_id_bytes=allowed.nbytes)
    return allowed,dict(grid_states=n,hour_month_day_lag_levels=levels,main_rank_numeric=rank,
                        main_rank_exact=exact_main_rank,rank_cutoff_ambiguous=near_rank,
                        retained=len(allowed),redundant=exact_redundant,ambiguous=near,
                        numeric_exact_disagreements=disagreements,classifications=classes,
                        logical_work=paid)


def construct(routers):
    grid=prior.grid_by_leaf(routers)
    if not grid:
        raise ValueError("empty routed grid")
    allowed={}
    routes={}
    charges=Counter()
    for route,signs in sorted(grid.items()):
        allowed[route],record=route_filter(signs)
        routes[str(route)]=record
        charges.update(record["logical_work"])
    visits=0
    def descend(r,depth):
        nonlocal visits
        if r not in routers:
            visits+=depth*len(grid[r])
            return
        _,left=routers[r]
        descend(left,depth+1)
        descend(left+1,depth+1)
    descend(0,0)
    charges.update(grid_states_enumerated=7776,grid_router_predicate_decisions=visits,
                   grid_signed_predicates_materialized=7776*45,
                   all_route_candidate_classifications=len(routes)*990)
    digest=hashlib.sha256()
    for r,arr in allowed.items():
        digest.update(f"{r} {len(arr)}\n".encode())
        digest.update(arr.astype(">i8",copy=False).tobytes())
    receipt=dict(width=45,dictionary_size=990,grid_states=7776,
        grid_axes="24 hours x 12 months x 3 workday/Saturday/Sunday classes x 9 known-or-missing lag levels",
        criterion="Retain signed product outside intercept + signed main-effect span on this warm leaf.",
        numeric_test=dict(method="Project each product onto the absolute-threshold SVD column basis of the main design; classify by its maximum absolute residual.",
                          absolute_rank_tolerance=TOL,absolute_residual_tolerance=TOL,
                          ambiguous_interval=[TOL/10,10*TOL],batch_columns=BATCH),
        exact_test="The routed grid is checked to be Cartesian. Independent exact integer elimination proves the unary main-effect span on each axis covers every level. A function is additive iff it equals its four one-axis anchor evaluations minus three times its global anchor on every row. The integer maximum absolute violation decides the classification, including any numeric ambiguity.",
        classifications_columns=list(COLUMNS),routes=routes,work=dict(charges),
        retained_ids_sha256=digest.hexdigest(),id_representation="Read-only native intp arrays of coordinate pairs; retained_id_bytes counts their numerical buffers.",
        router_splits={str(r):list(v) for r,v in sorted(routers.items())})
    return allowed,receipt


def build_filters(tree):
    """Return {integer route: read-only (n,2) intp array}, receipt, time/memory."""
    routers=routers_of(tree)
    start=time.perf_counter_ns()
    allowed,receipt=construct(routers)
    elapsed=time.perf_counter_ns()-start
    gc.collect()
    inherited=tracemalloc.is_tracing()
    if not inherited:
        tracemalloc.start()
    baseline,old_peak=tracemalloc.get_traced_memory()
    try:
        duplicate,checked=construct(routers)
        current,peak=tracemalloc.get_traced_memory()
    finally:
        if not inherited:
            tracemalloc.stop()
    if checked!=receipt or any(not np.array_equal(v,duplicate[k]) for k,v in allowed.items()):
        raise ArithmeticError("traced commissioning replay differed")
    resource=dict(construction_ns=elapsed,traced_commissioning_current_extra_bytes=current-baseline,
        traced_commissioning_peak_extra_bytes=max(0,peak-baseline),
        inherited_tracer_peak_may_include_earlier_work=bool(inherited and old_peak>baseline),
        retained_numeric_id_bytes=sum(a.nbytes for a in allowed.values()),
        measured_construction_passes=1,separate_traced_construction_passes=1,
        scope="Measured construction includes grid enumeration, routing, both classification methods, all receipts and allowed arrays. Module imports and additional post-admission rank analysis are separate. Allocation peak is Python/NumPy tracemalloc coverage, not process RSS.")
    return allowed,receipt,resource


def incremental_ranks(tree,selected):
    """Exact ordered rank increments per admitted roster, including dependent terms."""
    grid=prior.grid_by_leaf(routers_of(tree))
    selected={int(r):v for r,v in selected.items()}
    unexpected=set(selected)-set(grid)
    if unexpected:
        raise ValueError(f"rosters contain unknown router leaves: {unexpected}")
    routes={}
    for r,signs in sorted(grid.items()):
        pairs=[]
        for item in selected.get(r,()):
            if isinstance(item,(int,np.integer)):
                if not 0<=item<len(PAIRS):
                    raise ValueError("unknown lexicographic pair ID")
                pair=PAIRS[item]
            else:
                pair=tuple(map(int,item))
                if len(pair)!=2 or not 0<=pair[0]<pair[1]<45:
                    raise ValueError("invalid interaction features")
            if pair in pairs:
                raise ValueError("repeated interaction in final roster")
            pairs.append(pair)
        routes[str(r)]=prior.identities(signs,pairs)
    return dict(method="Exact integer Gram matrix and fraction-free rational pivot profile, in admission order. Every dependent-term identity is separately checked on all route input rows.",
                grid_states=sum(len(v) for v in grid.values()),
                roster_terms=sum(len(v["terms"]) for v in routes.values()),
                independent_directions_added=sum(v["independent_directions_added"] for v in routes.values()),
                routes=routes)
