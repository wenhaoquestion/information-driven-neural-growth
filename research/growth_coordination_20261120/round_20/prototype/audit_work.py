"""Recover observed-meter operation charges from masks, nomination histories and issued evidence."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import numpy as np
from check_ledgers import OUT,HERE,LAWS,SCENARIOS,SEEDS,CLOCKS,f,N,W,B,digest,eq

def main():
    with (OUT/'phase_resources.csv').open() as src:
        phases={(a['law'],a['scenario'],int(a['seed']),int(a['delay']),a['policy'],a['phase']):a for a in csv.DictReader(src)}
    count=Counter()
    for law in LAWS:
        for sc in SCENARIOS:
            with np.load(OUT/f'{law}_{sc}.npz') as ledger,gzip.open(OUT/f'{law}_{sc}.jsonl.gz','rt') as ev:
                for s,line in zip(SEEDS,ev,strict=True):
                    row=json.loads(line);y=ledger[f'seed_{s}_released_labels'];v=y>=0;both=v.all(axis=2);north=v[:,:,0]&~v[:,:,1];south=v[:,:,1]&~v[:,:,0]
                    single=(north|south).sum(axis=1)
                    for d in CLOCKS:
                        for m,rec in row['clocks'][str(d)]['policies'].items():
                            work=rec['work'];tail=rec['before_terminal_work']['scored']
                            for name,vals in [('warm_origin',work['warm']),('commission',work['cut_work']),('scored_ordinary',tail),
                                ('terminal',{k:work['scored'][k]-z for k,z in tail.items()})]:
                                rr=phases.pop((law,sc,s,d,m,name))
                                for k,x in vals.items():eq(int(rr[k]),x,k)
                                count['phase_rows']+=1
                            for phase,lo,hi in [('warm',0,W),('scored',W,B)]:
                                w=work[phase];sl=slice(lo,hi);n=(hi-lo)*N;sing=int(single[sl].sum());y0=y[sl]
                                expected=dict(north_only_rows=north[sl].sum(),south_only_rows=south[sl].sum(),neither_rows=(~v[sl].any(axis=2)).sum(),complete_rows=both[sl].sum(),
                                    feedback_digest_bytes=2*n,reading_zero_cells=(y0==0).sum(),reading_one_cells=(y0==1).sum(),served_score_panels=hi-lo,
                                    observed_bank_single_rows=sing if m=='bank_oo' else 0,observed_bank_single_marginalizations=sing*11 if m=='bank_oo' else 0,
                                    bank_dense_single_expert_rows=sing*1331 if m=='bank_oo' else 0)
                                for k,z in expected.items():eq(w[k],int(z),k)
                            w=work['scored'];rr=rec['rankings'];pp=[p for p in rec['progress'] if p['used']];srv=rec['split_service']
                            rank=sum(single[e['history_block_ids']].sum() for e in rr) if m in f.RANK_O else 0
                            info=lambda v:single[v['block_id']]
                            cmp=2*sum(info(p) for p in pp) if m in f.GATE_O else 0
                            pc=sum(info(p) for p in pp if p['parent_loss'] is not None) if m in f.GATE_O else 0
                            sv=2*sum(info(p) for p in srv) if m in f.GATE_O else 0
                            for k,z in dict(observed_fit_single_rows=rank,observed_fit_single_marginalizations=rank*11,
                                observed_fit_compatible_state_terms=rank*22,active_comparison_single_rows=cmp,active_parent_single_rows=pc,
                                active_service_single_rows=sv,ineligible_split_candidates=121*sum(e['ineligible_splits'] for e in rr)).items():
                                eq(w[k],int(z),k)
                            count['native_paths']+=1
                            for k in ('ranked_candidates','candidate_score_rows','observed_fit_single_marginalizations','bank_dense_single_expert_rows',
                                      'active_comparison_single_rows','active_parent_single_rows','ineligible_split_candidates'):
                                count[k]+=sum(work[phase][k] for phase in ('warm','cut_work','scored'))
    assert not phases
    receipt=dict(status='PASS',controlled_sha256=digest(OUT/'controlled.json'),checker_sha256=digest(Path(__file__)),phase_table_sha256=digest(OUT/'phase_resources.csv'),totals=count)
    (HERE/'work_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(count,flush=True)
if __name__=='__main__':main()
