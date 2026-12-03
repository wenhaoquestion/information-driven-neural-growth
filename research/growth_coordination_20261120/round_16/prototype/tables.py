"""Publish seed denominators, mean loss tables, review transfer and generator reachability."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

import numpy as np

from scores import ARMS, LAWS, MODES, OUT, SEEDS, write
from population import ENTRIES

NAMES={"shared":"Shared pair","one_overlap":"One shared coordinate","disjoint":"Disjoint triple",
       "pair":"Added pair","stationary":"Stationary"}
LABELS={"base":"Base q","warm_anchor":"Fixed warm anchor","warm_two":"Two fixed warm pairs",
        "warm_child":"Fixed warm child","warm_flat":"Fixed warm flat triple","immediate":"Immediate flat",
        "served_parent":"Served parent","flat":"Flat triples","shifted_parent":"Shifted parent",
        "ranked_generator":"Ranked generator","pair_residual":"Pair residual","named":"Named-term gate",
        "bayes":"Bayes forecast"}


def load(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))


def mus(rows,col):
    return mean(float(r[col]) for r in rows)


def index(rows,keys):
    result=defaultdict(list)
    for r in rows:
        result[tuple(r[k] for k in keys)].append(r)
    return result


def generators():
    allrows=[]
    for law in LAWS:
        with gzip.open(OUT/f"{law}.jsonl.gz","rt") as events,np.load(OUT/f"{law}.npz") as arrays:
            for seed,line in zip(SEEDS,events,strict=True):
                rec=json.loads(line); assert rec["seed"]==seed
                get=lambda name:arrays[f"seed_{seed}_{name}"]
                aliases,oracle_aliases=get("panel_unique_counts"),get("oracle_panel_unique_counts")
                u,v=rec["U"],rec["V"]; old,new=ENTRIES[u][0],ENTRIES[v][0]
                for ci,d in enumerate((2,1)):
                    clock=rec["clocks"][str(d)]
                    for mi,m in enumerate((*MODES,"named")):
                        named=m=="named"; arm=clock["oracle"] if named else clock["policies"][m]
                        cut=arm["commission"];a=(cut or {}).get("anchor_id"); p=(cut or {}).get("ranked_parent_id")
                        g=tuple((cut or {}).get("generator_pair") or ())
                        libs=arm["eligible_residual_ids"]
                        n=len(libs)
                        obs=(oracle_aliases[ci] if named else aliases[ci,mi])[24:]
                        allrows.append(dict(law=law,seed=seed,delay=d,policy=m,true_warm=u,true_added=v,
                            anchor=a,ranked_parent=p,anchor_correct=int(a==u),generator=" ".join(map(str,g)),
                            generator_index_overlap_with_warm=len(set(old)&set(g)),generator_index_overlap_with_added=len(set(new)&set(g)),
                            generator_contained_in_new_triple=int(bool(g) and len(new)==3 and set(g)<=set(new)),
                            changed_residual_eligible=int(v in libs),generated_physical=(n-1)//4,
                            signed_candidates=n-1,distinct_full_cube_functions=n,issued_panels=len(obs),
                            panels_with_aliases=int((obs<n).sum()),minimum_distinct_panel=int(obs.min()),
                            mean_distinct_panel=float(obs.mean()),maximum_distinct_panel=int(obs.max())))
    write("seed_generators.csv",allrows)
    return allrows


def main():
    gs=generators()
    scores=index(load("seed_scores.csv"),("law","delay","window","policy"))
    ss=index(load("seed_service.csv"),("law","delay","window","policy"))
    paired={tuple(r[k] for k in ("law","delay","window","left","right","metric")):r for r in load("paired_intervals.csv")}
    ps=index(load("population.csv"),("law","delay","phase","policy","anchor_stratum"))
    resource=[]
    sub=[]
    with (OUT/"review_service.csv").open() as f:
        reviews=defaultdict(lambda:[0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.])
        for r in csv.DictReader(f):
            g=reviews[r["law"],r["delay"],r["phase"],r["policy"]]
            for j,key in enumerate(("historical_rows","historical_gain","fresh_cases","fresh_gain","fresh_conditional_expected_gain","qualified","installed","terminal","nominee_includes_false","nominee_exact")):
                g[j+1]+=float(r[key])
            g[0]+=1
            if r["installed"]=="1":
                g[11]+=float(r["subsequent_cases"]);g[12]+=float(r["subsequent_exact_cases"])
    for law in LAWS:
        for d in ("2","1"):
            for phase in ("stable","changed"):
                for mode in (*MODES[6:],"named"):
                    n,h,hg,nf,fg,eg,ok,inst,tail,false,true,future,exact=reviews[law,d,phase,mode]
                    sub.append(dict(law=law,delay=d,phase=phase,policy=mode,reviews=int(n),historical_rows=int(h),
                        mean_fit_gain_per_row=hg/h if h else None,fresh_rows=int(nf),mean_fresh_gain_per_row=fg/nf if nf else None,
                        mean_fresh_expected_gain_per_row=eg/nf if nf else None,qualified=int(ok),installed=int(inst),
                        terminal_openings=int(tail),false_nominees=int(false),exact_nominees=int(true),
                        installed_later_cases=int(future),installed_later_exact_cases=int(exact)))
    write("review_summary.csv",sub)
    header=["# Controlled losses and exact service","",
            "The two-block release is primary. Every loss uses all 12,288 scored cases per seed, including 2,048 stable and 10,240 changed cases. Losses below are mean cumulative nats over all 24 paired seeds. Exact service uses the complete signed model on the 12-feature cube.",""]
    for d in ("2","1"):
        header += [f"## {d}-block release","",
                   "| Policy | "+" | ".join(NAMES[l] for l in LAWS)+" |","| --- |"+" ---: |"*len(LAWS)]
        for m in ARMS:
            xs=[mus(scores[l,d,"full",m],"observed_nats") for l in LAWS]
            header.append("| "+LABELS[m]+" | "+" | ".join(f"{x:,.2f}" for x in xs)+" |")
        header+=["","| Served parent minus flat | Full observed nats [95%] | Full expected nats [95%] | Lower / tied / higher | Changed exact, parent | Changed exact, flat |",
                 "| --- | ---: | ---: | ---: | ---: | ---: |"]
        for l in LAWS:
            a,b=[paired[l,d,"full","served_parent","flat",k] for k in ("observed","expected")]
            fmt=lambda v:f"{float(v['mean']):+.2f} [{float(v['lo']):+.2f}, {float(v['hi']):+.2f}]"
            se=[mus(ss[l,d,"changed",m],"exact_fraction") for m in ("served_parent","flat")]
            header.append(f"| {NAMES[l]} | {fmt(a)} | {fmt(b)} | {a['negative']} / {a['tied']} / {a['positive']} | {se[0]:.2%} | {se[1]:.2%} |")
        header+=["","| Changed-phase service | Reached, parent / flat | Median first lag in blocks among hits, parent / flat | Last issue exact, parent / flat | False-term cases, parent / flat |",
                 "| --- | ---: | ---: | ---: | ---: |"]
        for l in LAWS:
            pairs=[ss[l,d,"changed",m] for m in ("served_parent","flat")]
            attained=[[int(r["first_exact_lag"]) for r in xs if r["first_exact_lag"]] for xs in pairs]
            joined=lambda vals:" / ".join(str(v) for v in vals)
            med=joined((f"{median(k):g}" if k else "—") for k in attained)
            end=joined(sum(int(r["end_exact"]) for r in x) for x in pairs)
            false=joined(sum(int(r["false_signed_cases"]) for r in x) for x in pairs)
            header.append(f"| {NAMES[l]} | {joined(map(len,attained))} | {med} | {end} | {false} |")
        header+=[""]
    header += ["An approximate 95% interval uses the paired seed mean ± 1.96 sample standard errors. The three counts use an absolute tie tolerance of 10⁻⁸ nats. Censored streams contribute every case to losses, exact-service fractions and false-term exposure. Each changed-phase denominator is 245,760 cases. The named gate knows the physical residual and learns its coefficient using the same release process. The Bayes forecast knows the entire law.","",
               "[All seed scores](seed_scores.csv) · [All seed and clock differences](seed_contrasts.csv) · [All paired intervals](paired_intervals.csv) · [Service episodes and misses](seed_service.csv) · [Nominations and later service](review_service.csv)"]
    (OUT/"tables.md").write_text("\n".join(header)+"\n")
    for law in LAWS:
        for d in ("2","1"):
            for phase in ("stable","changed"):
                for mode in (*MODES,"named"):
                    for stratum in ("correct","wrong_coefficient","wrong_pair","empty"):
                        cases=ps.get((law,d,phase,mode,stratum),[])
                        entry=dict(law=law,delay=d,phase=phase,policy=mode,anchor_stratum=stratum,seeds=len(cases))
                        for k in ("physical_target_reachable","exact_function_representable","best_risk",
                                  "excess_above_bayes","mean_issued_population_risk","excess_over_library_optimum"):
                            entry[k]=mus(cases,k) if cases else None
                        resource.append(entry)
    write("population_strata.csv",resource)
    print("Published all score tables, generator collisions, trial and population strata",flush=True)


if __name__=="__main__":main()
