"""Compare native work to independent row/byte counts on matched synthetic opportunities."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import numpy as np


from check_counterexamples import WIDTH, WARM, witness_panels

PROTO=Path(__file__).resolve().parents[1]/"prototype"
sys.path.insert(0,str(PROTO))
from generator_head import GeneratorHead

POLICIES=("served_parent","flat","ranked_generator","warm_child","warm_flat")
FIXED={"warm_child","warm_flat"}
P,T=66,220
ROW=8+WIDTH+1
INTP=np.dtype(np.intp).itemsize


def data(empty,missing=False):
    rows=witness_panels(empty)
    if empty:
        # Balanced labels within each sign. Every pair is constant and the
        # nearest correcting triple parameter merely ties the empty predictor.
        q,z,_=rows[0]
        rows=[(q,z,np.tile((0,1),32).astype(np.int8)) for _ in rows]
    if missing:
        q,z,y=rows[30]
        rows[30]=(q,z,np.full_like(y,-1))
    return rows


def account_kernel(c,n,m,scope,anchor,generated,reuse,extent,gains):
    scope=scope+"_"
    c[scope+"candidate_rows"]+=n*(4*m+1)
    if not n or (gains and not m):
        return 0
    c[scope+"base_losses"]+=n
    c[scope+"anchor_products"]+=n*anchor
    workspace=n*(ROW+24+anchor)
    if not m:
        return workspace+8
    extra=int(generated and not reuse)
    c[scope+"generator_products"]+=n*extra
    c[scope+"sign_multiplications"]+=n*(m+extra if generated else (extent-1)*m)
    c[scope+"pair_products"]+=n*m
    c[scope+"offset_losses"]+=4*n
    c[scope+"contraction_terms"]+=2*n*m
    return workspace+n*(extra+m+32+16)+16+(16+32)*m+8


def verify(rows,L,mode):
    h=GeneratorHead(WIDTH,mode,L,WARM)
    fixed=mode in FIXED
    warm,cut,scored=Counter(),Counter(),Counter()
    valid=[int((y>=0).sum()) for _,_,y in rows]
    seen_pending={};peak_pending=0;peak_kernel=0;peak_cut=0
    ranks=[]
    for t,(q,z,y) in enumerate(rows):
        n=len(y)
        due=t-L
        if due>=0:
            h.release(due,rows[due][2])
            seen_pending.pop(due)
            if t<=WARM:
                peak_kernel=max(peak_kernel,account_kernel(warm,valid[due],P,"raw",0,False,False,2,True))
        o=h.issue(t,q,z)
        if t<WARM:
            seen_pending[t]=n*(ROW-1)
            warm["pending_payload_bytes_written"]+=seen_pending[t]
        else:
            a=int(bool(o.anchor_id))
            generator=h.generator_pair
            generated=generator is not None
            reuse=generated and a and generator==h.entries[o.anchor_id][:-1]
            if mode in ("flat","warm_flat"):
                m=T
            elif mode=="ranked_generator" or a:
                m=WIDTH-2
            else:
                m=0
            ids=1+4*m
            if t==WARM:
                arrived=range(WARM-L+1)
                cut["catalog_physical_examined"]=T
                cut["generated_physical_terms"]=m
                cut["generated_signed_ids"]=4*m
                cut["original_ranking_entries"]=1+4*P
                warm["raw_score_blocks"]=len(arrived)
                warm["score_decay_entries"]=len(arrived)*(1+4*P)
                if fixed:
                    cut["archive_reread_blocks"]=len(arrived)
                    cut["archive_reread_rows"]=sum(len(rows[j][2]) for j in arrived)
                    cut["archive_reread_valid"]=sum(valid[j] for j in arrived)
                    cut["archive_reread_bytes"]=cut["archive_released_bytes"]=cut["archive_reread_rows"]*ROW
                    cut["residual_score_blocks"]=len(arrived)
                    cut["score_decay_entries"]=ids*len(arrived)
                    cut["residual_ranking_entries"]=ids
                    warm["warm_archive_bytes"]=cut["archive_reread_bytes"]
                    for j in arrived:
                        peak_kernel=max(peak_kernel,account_kernel(cut,valid[j],m,"residual",a,generated,reuse,3,True))
                static=2*P*INTP+(4*P+1)*8+(3+generated)*m*INTP+8*fixed*ids
                history=0 if fixed else sum(len(rows[j][2])*ROW for j in range(due-3,due+1))
                peak_cut=static+history+sum(seen_pending.values())+cut["archive_reread_bytes"]
            if o.ranking is not None:
                history=range(due-3,due+1)
                assert list(history)==list(o.ranking["history_block_ids"])
                v=sum(valid[j] for j in history)
                r=sum(len(rows[j][2]) for j in history)
                assert o.ranking["history_valid_rows"]==v and o.ranking["neighborhood_size"]==ids
                ranks.append(t)
                scored["history_searches"]+=1
                scored["history_reread_blocks"]+=len(history)
                scored["history_reread_rows"]+=r
                scored["history_reread_valid_rows"]+=v
                scored["history_reread_bytes"]+=r*ROW
                scored["ranked_entries"]+=ids
                peak_kernel=max(peak_kernel,account_kernel(scored,v,m,"history",a,generated,reuse,3,False))
            nom=o.nominee_id is not None
            served=int(bool(o.incumbent_id))
            shadow=int(bool(o.nominee_id))
            scored["served_anchor_products"]+=a*n
            scored["served_residual_products"]+=served*n
            scored["shadow_residual_products"]+=shadow*n
            scored["forecast_sign_multiplications"]+=(a+2*served+2*shadow)*n
            scored["shadow_rows"]+=nom*n
            scored["nominations"]+=int(nom)
            scored["reviews"]+=int(nom)
            scored["review_loss_rows"]+=2*valid[t]*nom
            seen_pending[t]=n*((ROW-1)*(not fixed)+16*nom)
            scored["pending_payload_bytes_written"]+=seen_pending[t]
        peak_pending=max(peak_pending,sum(seen_pending.values()))
    for t in range(len(rows)-L,len(rows)):
        h.release(t,rows[t][2],terminal=True)
    w=h.accounting()
    for group,count in (("warm",warm),("cut_work",cut),("scored",scored)):
        for key,value in count.items():
            assert w[group][key]==value, (mode,L,group,key,w[group][key],value)
        for scope in ("raw","residual","history"):
            for k in ("candidate_rows","base_losses","offset_losses","anchor_products","pair_products",
                      "generator_products","sign_multiplications","contraction_terms"):
                key=scope+"_"+k
                assert w[group][key]==count[key],(group,key)
    assert w["static_array_bytes"]==static and w["peak_cut_numeric_bytes"]==peak_cut
    assert w["history_numeric_bytes"]==(0 if fixed else ROW*sum(len(r[2]) for r in rows[-4:]))
    assert w["state_array_bytes"]==static+w["history_numeric_bytes"] and w["pending_payload_bytes"]==0
    expected_peak=peak_cut if fixed else static+w["history_numeric_bytes"]+peak_pending
    assert w["peak_state_array_bytes"]==expected_peak
    assert w["peak_archive_bytes"]==cut["archive_reread_bytes"]
    assert w["peak_pending_payload_bytes"]==peak_pending and w["peak_group_workspace_bytes"]==peak_kernel
    assert w["entry_metadata_bytes"]>0 and len(w["eligible_ids"])==ids
    return w,tuple(ranks)


def show_clock(rows,L):
    result={mode:verify(rows,L,mode) for mode in POLICIES}
    assert result["served_parent"][1]==result["flat"][1]==result["ranked_generator"][1]
    assert len({w["entry_metadata_bytes"] for w,r in result.values()})==1
    for mode,(w,r) in result.items():
        s=w["scored"]
        print(L,mode,"searches/reread/ranked/candidate/offset/sign/terms",
              [s[k] for k in ("history_searches","history_reread_rows","ranked_entries","history_candidate_rows",
                              "history_offset_losses","history_sign_multiplications","history_contraction_terms")])
        print("  reviews/shadow/review losses/forecast multiplications/pending written",
              [s[k] for k in ("reviews","shadow_rows","review_loss_rows","forecast_sign_multiplications","pending_payload_bytes_written")])
        print("  static/end/peak/workspace/pending/catalog/eligible/receipt",
              [w[k] for k in ("static_array_bytes","state_array_bytes","peak_state_array_bytes","peak_group_workspace_bytes",
                              "peak_pending_payload_bytes","entry_metadata_bytes","residual_id_metadata_bytes","commission_receipt_metadata_bytes")])
        cut=w["cut_work"]
        print("  cut archive read in rows/bytes, candidate rows",cut["archive_reread_rows"],cut["archive_reread_bytes"],cut["residual_candidate_rows"])
    return result


def published_times():
    doc=json.loads((PROTO/"timing.json").read_text())
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    assert doc["status"]=="PASS" and doc["model_lock_sha256"]==sha(PROTO/"model_lock.json")
    assert doc["script_sha256"]==sha(PROTO/"timing.py")
    for L in (2,1):
        for mode in ("served_parent","flat"):
            r=doc["arms"][f"{mode}_{L}"]
            s=r["outcome"]["work"]["scored"]
            print("published rehearsal",L,mode,"later issue, scored release (us), ranks, traced issue bytes",
                  r["median_us_per_call"]["later_scored_issue"],r["median_us_per_call"]["scored_release"],
                  s["history_searches"],r["allocation_high_water"]["later_scored_issue"]["peak_over_endpoints_bytes"])


def registered_shared():
    res=PROTO/"results"
    report=json.loads((res/"resources.json").read_bytes())
    assert report["status"]=="PASS"
    assert report["hashes"]["source"]==hashlib.sha256((res/"controlled.json").read_bytes()).hexdigest()
    assert report["hashes"]["timing"]==hashlib.sha256((PROTO/"timing.json").read_bytes()).hexdigest()
    shared=report["conditions"]["shared"]
    seeds=shared["per_seed"]
    assert sorted(map(int,seeds))==list(range(91600,91624))
    for lag in ("2","1"):
        for mode,m in (("served_parent",10),("flat",220)):
            measures=[]
            for row in seeds.values():
                metrics=row[lag][mode]["metrics"]
                n=metrics["history_rows"]
                assert metrics["history_candidate_rows"]==(4*m+1)*n
                assert metrics["history_distinct_log_losses"]==5*n
                assert metrics["history_candidate_sign_multiplications"]==n*m*(2 if mode=="flat" else 1)
                measures.append([metrics[f] for f in ("searches","history_candidate_rows","history_distinct_log_losses","issued_shadow_rows")])
            averages=np.mean(measures,axis=0)
            reference=shared["mean"][lag][mode]
            np.testing.assert_allclose(averages,[reference[f] for f in ("searches","history_candidate_rows","history_distinct_log_losses","issued_shadow_rows")],rtol=0,atol=1e-8)
            print("registered shared",lag,mode,"mean searches/candidate rows/loss evaluations/shadow forecasts",averages.tolist())


if __name__=="__main__":
    for empty in (False,True):
        print("empty anchor",empty)
        for L in (2,1):
            show_clock(data(empty),L)
    missing=data(True,missing=True)
    for mode in POLICIES[:3]:
        w,r=verify(missing,2,mode)
        assert w["scored"]["history_reread_valid_rows"]==w["scored"]["history_reread_rows"]-4*64
    published_times()
    registered_shared()
