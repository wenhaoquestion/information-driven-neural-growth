"""Check conceptual and actual tree search work against independently priced original ranks and fresh rows."""
from collections import Counter
import gzip
import json
from pathlib import Path
import numpy as np
from check_ledgers import HERE,OUT,LAWS,CLOCKS,MODES,W,B,N,J,digest,eq


def expect(rec,values):
    for k,v in values.items():eq(rec[k],int(v),k)


def check_ranks(w,ranks,objective):
    rows=lambda r:r['complete_rows'] if objective=='marginal' else r['discordant_rows']
    expect(w,dict(rankings=len(ranks),eligible_splits=sum(r['eligible_splits'] for r in ranks),
        ineligible_splits=sum(r['ineligible_splits'] for r in ranks),distinct_partitions=sum(r['distinct_partitions'] for r in ranks),
        candidate_score_rows=sum(r['candidate_count']*rows(r) for r in ranks),split_candidates=121*sum(r['eligible_splits'] for r in ranks),
        ranked_candidates=sum(r['candidate_count'] for r in ranks)))


def main():
    totals=Counter();manifest=json.loads((OUT/'controlled.json').read_text())
    for law in LAWS:
        with np.load(OUT/(law+'.npz')) as pack,gzip.open(OUT/(law+'.jsonl.gz'),'rt') as events:
            for line in events:
                row=json.loads(line);s=row['seed'];state=pack[f'seed_{s}_label_states'];disc=(state==1)|(state==2)
                for d in CLOCKS:
                    for m in MODES[:11]:
                        rec=row['clocks'][str(d)]['policies'][m];w=rec['work'];scope=w['scored'];warm=w['warm'];cut=w['cut_work']
                        assert w['terminal'] and not w['pending_blocks'] and not w['pending_rows'] and not w['pending_payload_bytes']
                        check_ranks(scope,rec['rankings'],'marginal' if m in ('marginal','marginal_root') else 'conditional')
                        r=rec['commission']
                        ranks=([r['root_ranking']]+r['warm_rankings']) if r and r['root_ranking'] else []
                        check_ranks(cut,ranks,'conditional')
                        for name,work,a,b in [('warm',warm,0,W),('scored',scope,W,B)]:
                            n=(b-a)*N
                            expect(work,dict(issued_rows=n,released_rows=n,issue_blocks=b-a,release_blocks=b-a,validated_features=J*n,
                                     complete_rows=n,discordant_rows=disc[a:b].sum(),terminal_releases=d if a==W else 0))
                            if m=='bank':
                                count=1+10+J*11*10
                                expect(work,dict(bank_expert_rows_scored=count*disc[a:b].sum(),bank_score_offset_rows=11*disc[a:b].sum(),
                                           bank_expert_rows_issued=n*count if a==W else 0,bank_scores_appended=b-a,
                                           bank_scores_evicted=b-a if a==W else b-a-4,bank_weights_normalized=(b-a)*count if a==W else 0,
                                           bank_row_offset_probabilities=n*11 if a==W else 0))
                        ev=rec['reviews'];pp=rec['progress']
                        use=[p for p in pp if p['used']]
                        info=lambda p:p['complete_count'] if m in ('marginal','marginal_root') else p['discordant_count']
                        expect(scope,dict(used_shadow_panels=len(use),discarded_shadow_panels=len(pp)-len(use),shadow_panels=len(pp),
                                  installs=sum(v['installed'] for v in ev),terminal_qualified_uninstalled=sum(v['terminal'] and v['qualified'] for v in ev),
                                  upper_crossings=sum(v['reason']=='upper' for v in ev),lower_crossings=sum(v['reason']=='lower' for v in ev),
                                  horizon_stops=sum(v['reason']=='horizon' for v in ev),terminal_censored=sum(v['reason']=='terminal_censored' for v in ev),
                                  comparison_loss_rows=2*sum(info(v) for v in use),parent_comparison_loss_rows=sum(info(v) for v in use if v['parent_loss'] is not None),
                                  service_comparisons=len(rec['service_comparisons']),immediate_edits=len(rec['immediate_edits'])))
                        totals['costed_native_paths']+=1;totals['ranked_candidate_evaluations']+=scope['ranked_candidates']+cut['ranked_candidates']
                        totals['dense_candidate_case_rows']+=scope['candidate_score_rows']+cut['candidate_score_rows']
                        totals['issued_stump_expert_case_rows']+=scope['bank_expert_rows_issued']+warm['bank_expert_rows_issued']
    out=dict(status='PASS',freeze_sha256=manifest['freeze_sha256'],controlled_sha256=digest(OUT/'controlled.json'),
             source_sha256=digest(Path(__file__)),counts=totals)
    (HERE/'work_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(totals)
if __name__=='__main__':main()
