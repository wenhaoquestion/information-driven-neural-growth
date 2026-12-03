"""Exhaustive 144-cell calendar dictionary geometry. No observations or forecasts are inputs."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
CELLS=tuple(product(range(24),range(3),range(2)))  # Weekday/Sat/Sun; north/south
ALL=(1<<len(CELLS))-1
NAMES=tuple(f"hour_ge_{h:02d}" for h in range(1,24))+("weekday","saturday","sunday","north")
AXIS=(0,)*23+(1,)*3+(2,)
COEFF=(-2,-1,1,2)  # Double the physical coefficient; use integer arithmetic.
PAIRS=tuple(x for x in combinations(range(27),2) if len({AXIS[j] for j in x})==2)
TRIPLES=tuple(x for x in combinations(range(27),3) if len({AXIS[j] for j in x})==3)
SINGLES=tuple((j,) for j in range(27))


def primitive(i,cell):
    hour,day,direction=cell
    if i<23:
        flag=hour>=i+1
    elif i<26:
        flag=day==i-23
    else:
        flag=direction==0
    return 1 if flag else -1


def phi(coords,cell):
    out=1
    for i in coords:
        out*=primitive(i,cell)
    return out


def dictionary(support):
    entries={}
    for ids in support:
        positive=sum(1<<k for k,cell in enumerate(CELLS) if phi(ids,cell)>0)
        for coefficient in COEFF:
            entries[ids,coefficient]=(abs(coefficient),positive if coefficient>0 else ALL^positive)
    return entries


def distance(a,b):
    return 144 if a[0]!=b[0] else (a[1]^b[1]).bit_count()


def label(entity):
    ids,degree=entity
    return [*[NAMES[i] for i in ids],degree/2]


def closest(a,lib):
    ds={e:distance(a,b) for e,b in lib.items()}
    nearest=min(ds.values())
    return nearest,[e for e,v in ds.items() if v==nearest]


def on_support(a,b,mask):
    if a[0]!=b[0]:
        return mask==0
    return not ((a[1]^b[1])&mask)


def mask_of(pred):
    return sum(1<<j for j,c in enumerate(CELLS) if pred(c))


def main():
    pairs,triples,singles=map(dictionary,(PAIRS,TRIPLES,SINGLES))
    assert (len(pairs),len(triples))==(380,276)
    both={**pairs,**triples}
    assert len(both)==len(set(both.values()))==656
    zero=(0,0)
    empty=((),0)
    lower={**pairs,empty:zero}
    aux={**singles,empty:zero}
    triple_hist,pair_hist,anchor_hist=Counter(),Counter(),Counter()
    alternatives={}
    nearest_triple_distance=min(distance(a,b) for a,b in combinations(triples.values(),2))
    nearest_pair_distance=min(distance(a,b) for a,b in combinations(pairs.values(),2))
    evaluations=0
    for (coords,coefficient),v in triples.items():
        hour,day,direction=coords
        h=hour+1
        m=min(h,24-h)
        near,matching=closest(v,lower)
        assert near==min(48,6*m)
        assert distance(v,zero)==144
        # Compare each signed distance at magnitude match to an independent direct product-ratio calculation.
        # The analytic minima below optimize the relative coefficient sign on each physical pair.
        ds={}
        for pair in PAIRS:
            x,y=pair
            a,b=(distance(v,pairs[pair,c]) for c in (-abs(coefficient),abs(coefficient)))
            if AXIS[y]==1:
                expected=72
            elif AXIS[x]==0:
                gap=abs(x-hour)
                expected=48+2*min(gap,24-gap)
            else:
                expected=6*m if x==day else 48+2*m
            assert min(a,b)==expected and a+b==144
            ds[pair]=min(a,b)
            evaluations+=2
        assert all(distance(v,pv)==144 for (_,c),pv in pairs.items() if abs(c)!=abs(coefficient))
        assert min(distance(v,b) for b in aux.values())>=near
        # Exclude every possible commissioned physical pair in turn, exactly as the lower-order arm does.
        changes=[]
        for anchor in PAIRS:
            rem=min(ds[e] for e in PAIRS if e!=anchor)
            expected=48 if m<8 and anchor==(day,direction) else 50 if m>8 and anchor==(hour,direction) else near
            assert rem==expected
            if rem!=near:
                changes.append(dict(excluded_pair=[NAMES[i] for i in anchor],distance=rem))
            anchor_hist[rem]+=1
        triple_hist[near]+=1
        if coefficient==2:
            alternatives["*".join(NAMES[i] for i in coords)]=dict(nearest_pair_distance=near,
                nearest_pairs_for_positive_unit=[label(e) for e in matching],min_if_anchor_excluded_changes=changes)
    for e,v in pairs.items():
        pair_hist[closest(v,aux)[0]]+=1
        assert distance(v,zero)==144

    # Full-grid exact predictions are distinguishable on a target-specific four-cell witness.
    # For each axis take the neighbor of the reference differing only on that axis.
    for ids in TRIPLES:
        h,day_idx,d=ids
        j=day_idx-23
        selected={(h,j,0),(h+1,j,0),(h,(j+1)%3,0),(h,j,1)}
        mask=mask_of(lambda c:c in selected)
        for coef in COEFF:
            v=triples[ids,coef]
            assert all(not on_support(v,pv,mask) for pv in lower.values())

    # All three factors vary on this incomplete support, which still aliases a pair.
    h,s,j=8,16,0
    tri=(h-1,23+j,26)
    pair=(s-1,26)
    diag=mask_of(lambda c: primitive(23+j,c)==primitive(h-1,c)*primitive(s-1,c))
    assert diag.bit_count()==64 and on_support(triples[tri,2],pairs[pair,2],diag)
    assert all({primitive(i,c) for ix,c in enumerate(CELLS) if diag&(1<<ix)}=={-1,1} for i in tri)

    def catalog(physical,entries):
        return [dict(coordinates=list(coords),positive_unit_mask_hex=f"{entries[coords,2][1]:036x}") for coords in physical]
    result=dict(scope="Input-support enumeration only. Each distinct cell counted once. No data files.",
        coordinates=NAMES,cell_encoding="bit 2*(3*hour+day)+direction, day=weekday:0,Saturday:1,Sunday:2, direction=north:0,south:1",
        coefficients=[c/2 for c in COEFF],physical_pairs=len(PAIRS),physical_triples=len(TRIPLES),
        signed_pairs=len(pairs),signed_triples=len(triples),unique_functions_with_zero=len(set(both.values())|{zero}),
        signed_pair_to_primitive_or_zero_minimum_histogram=dict(sorted(pair_hist.items())),
        signed_triple_to_registered_pair_or_zero_minimum_histogram=dict(sorted(triple_hist.items())),
        reference_to_zero_all=144,closest_distinct_signed_pairs=nearest_pair_distance,
        closest_distinct_signed_triples=nearest_triple_distance,triples_equal_a_pair_or_zero=0,
        signed_triple_lower_entry_distances_checked=len(triples)*len(lower),
        signed_triple_by_excluded_physical_pair_cases=len(triples)*len(PAIRS),
        signed_triple_by_excluded_physical_pair_minimum_histogram=dict(sorted(anchor_hist.items())),
        same_magnitude_signed_distances_in_formula_check=evaluations,
        nearest_by_triple=alternatives,physical_pair_masks=catalog(PAIRS,pairs),physical_triple_masks=catalog(TRIPLES,triples),
        confounded_support_size=diag.bit_count(),confounded_support_hex=f"{diag:036x}",
        four_cell_certificates_checked=len(triples))
    (HERE/"public_identifiability.json").write_text(json.dumps(result,indent=1,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if "histogram" in k or k in ("unique_functions_with_zero","closest_distinct_signed_pairs","closest_distinct_signed_triples")},indent=1))


if __name__=="__main__":
    main()
