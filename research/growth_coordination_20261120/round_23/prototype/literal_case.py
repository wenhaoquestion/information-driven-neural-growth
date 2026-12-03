"""All 386 literal native trajectories from issue zero for the prespecified field of simulated outcomes."""
import argparse
import json
from pathlib import Path
import numpy as np
import check_ledgers as ck
import literal_replay as v

def digest_trees(trees):return v.sha(json.dumps(trees,separators=(',',':')).encode()).hex()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--freeze',required=True);arg=ap.parse_args()
    ck.eq(ck.sha(v.HERE/'freeze.json'),arg.freeze)
    for n,h in json.loads((v.HERE/'freeze.json').read_text())['sha256'].items():ck.eq(ck.sha(ck.ROOT/n),h)
    start=ck.perf();p=ck.SOURCE/'common_subgroup_permanent.npz'
    with np.load(p) as z:tape,native=ck.load(z,92200,2)
    paths={};times={};T=len(tape)-tape.warm
    for order,(a,b) in v.ORDERS.items():
        begin=ck.perf();prev=v.replay(tape,2,order,0);ck.eq(prev.digests,native[b]['hash']);result=[]
        for k in range(1,T+1):
            cur=v.replay(tape,2,order,k);delta=v.compare(prev,cur,order,k);nonzero=np.where(np.any(delta!=0.,axis=1))[0]
            result.append(dict(k=k,hybrid_sha256=v.path_hash(cur.digests),hybrid_search_sha256=v.path_hash(cur.search_digests),
                served_tree_sha256=digest_trees([z[0] for z in cur.search]),held_and_expected_deltas={int(i+24):delta[i].tolist() for i in nonzero}))
            prev=cur
            if k%64==0:print('Complete independent warm starts',order,k,flush=True)
        ck.eq(prev.digests,native[a]['hash']);paths[order]=result;times[order]=ck.elapsed(begin)
    files=[Path(__file__),v.HERE/'literal_replay.py',v.OLD/'gate_head.py',v.OLD.parent.parent/'round_21/prototype/a_head.py',v.OLD.parent.parent/'round_19/prototype/tree_head.py']
    doc=dict(status='PASS',freeze_sha256=arg.freeze,source_archive_sha256=ck.sha(p),sources={p.relative_to(ck.ROOT).as_posix():ck.sha(p) for p in files},
        law='common_subgroup',seed=92200,delay=2,absolute_issues_in_each_complete_trajectory=216,number_of_independent_warm_starts=386,
        scores=list(v.METRICS),zero_tolerance_for_stored_deltas=0,orders=paths,order_costs=times,all_costs=ck.elapsed(start),
        cost_scope='Single fresh process, both orders. Whole-case wall and CPU include source read and output construction. RSS is the process lifetime high-water mark.')
    (v.HERE/'literal_representative.json').write_text(json.dumps(doc,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
