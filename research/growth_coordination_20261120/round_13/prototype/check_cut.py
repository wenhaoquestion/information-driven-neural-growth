"""Check the shared policy engine against independently computed warm-cut probabilities."""
import json
from pathlib import Path

import numpy as np
from anchor_head import AnchorHead

HERE = Path(__file__).resolve().parent
MODES = ('base','warm_anchor','warm_two','immediate','bank','single','protected')


def run():
    fixture = json.loads((HERE/'cut_fixture.json').read_text())
    rows = [(np.array(r['base']),np.array(r['signs']),np.array(r['labels'],float)) for r in fixture['rows']]
    scores_error, weights_error, issue_error = [], [], []
    def compare(actual,expected,errors):
        errors.append(float(np.max(np.abs(np.asarray(actual)-expected),initial=0)))
        np.testing.assert_allclose(actual,expected,atol=2e-12,rtol=0)
    for delay in (2,1):
        want=fixture['clocks'][str(delay)]
        for mode in MODES:
            h=AnchorHead(fixture['width'],mode,delay,fixture['warm_blocks'],allowed_pairs=fixture['pairs'])
            for t,(q,z,y) in enumerate(rows):
                if t>=delay:
                    h.release(t-delay,rows[t-delay][2])
                # Values supplied by the caller can change after issue.
                supplied_q,supplied_z=q.copy(),z.copy()
                panel=h.issue(t,supplied_q,supplied_z)
                supplied_q.fill(.98)
                supplied_z.fill(1)
                if t<3:
                    compare(panel.probabilities,q,issue_error)
                    continue
                state=want['cut' if t==3 else 'after_next_release']
                ids=state['legal_ids']
                if mode!='base':
                    assert h.anchor_id==want['anchor_id']
                if mode in ('immediate','bank','protected','warm_two'):
                    assert list(h.residual_ids)==ids
                if mode=='bank':
                    full=np.zeros(len(fixture['entries']))
                    full[ids]=state['bank_weights']
                    compare(h.weights,full,weights_error)
                if mode in ('immediate','protected'):
                    compare(h.residual_scores,state['scores'],scores_error)
                if mode=='immediate':
                    assert panel.residual_id==state['winner_id']
                if t!=3:
                    continue
                if mode!='base':
                    cut=h.commission_receipt
                    assert list(cut['arrived_warm_block_ids'])==want['arrived_warm_ids']
                    assert list(cut['pending_warm_block_ids'])==want['pending_warm_ids']
                    compare(cut['original_scores_at_cut'],want['original_scores_at_cut'],scores_error)
                    if mode in ('immediate','protected','warm_two'):
                        compare(cut['residual_scores_at_cut'],state['scores'],scores_error)
                    if mode=='bank':
                        compare(cut['bank_weights_at_cut'],state['bank_weights'],weights_error)
                first=want['first_scored_forecasts']
                key={'base':'base','bank':'bank','warm_two':'fixed_warm_two','immediate':'fixed_warm_two'}.get(mode,'A_only')
                compare(panel.probabilities,first[key],issue_error)
            for origin in range(len(rows)-delay,len(rows)):
                h.release(origin,rows[origin][2],terminal=True)
    return dict(status='PASS',clocks=[2,1],policies=MODES,anchor_by_delay={'1':5,'2':12},
                compared_score_vectors=len(scores_error),compared_weight_vectors=len(weights_error),
                compared_probability_vectors=len(issue_error),max_score_abs_error=max(scores_error),
                max_weight_abs_error=max(weights_error),max_probability_abs_error=max(issue_error))


if __name__=='__main__':
    out=run()
    print(json.dumps(out,indent=2))
