"""Compare the released engine to exhaustive enumeration using the originally issued probabilities."""
import json
from pathlib import Path

import numpy as np
from edit_head import EditHead

HERE=Path(__file__).resolve().parent


def main():
    fixture=json.loads((HERE/'boundary.json').read_text())
    rows=[(np.array(r['q']),np.array(r['z']),np.asarray(r['y'],float)) for r in fixture['rows']]
    max_error={'issued':0.,'shadow':0.,'history_loss':0.,'fresh_gain':0.}
    counts={'histories':0,'candidate_losses':0,'issued':0,'reviews':0,'terminal_qualifications':0}
    def near(a,b,key,tol=2e-12):
        err=float(np.max(np.abs(np.asarray(a)-b),initial=0))
        max_error[key]=max(max_error[key],err)
        assert err<=tol,(key,err)
    for delay in (2,1):
        expected=fixture['clocks'][str(delay)]
        for mode,timeline in expected['paths'].items():
            h=EditHead(fixture['width'],mode,delay,fixture['warm_blocks'],allowed_pairs=fixture['pairs'])
            for t in range(len(rows)+delay):
                origin=t-delay
                receipt=None
                if origin>=0:
                    receipt=h.release(origin,rows[origin][2],terminal=t>=len(rows))
                if t>=fixture['warm_blocks']:
                    item=timeline[t-fixture['warm_blocks']]
                    evt=item['review']
                    assert (receipt['review'] is None)==(evt is None)
                    if evt is not None:
                        r=receipt['review']
                        near(r['gain'],evt['gain'],'fresh_gain')
                        assert r['qualified']==evt['qualified'] and r['installed']==evt['installed']
                        counts['reviews']+=1
                        counts['terminal_qualifications']+=int(t>=len(rows) and r['qualified'])
                if t>=len(rows):continue
                q,z,_=rows[t]
                offered_q=q.copy();offered_z=z.copy()
                panel=h.issue(t,offered_q,offered_z)
                offered_q[:]=.04; offered_z[:]=1
                if t<fixture['warm_blocks']:
                    near(panel.probabilities,q,'issued')
                    continue
                assert panel.anchor_id==expected['anchor']
                assert tuple(panel.served_state)==tuple(item['served'])
                assert panel.challenger_state==(None if item['challenger'] is None else tuple(item['challenger']))
                assert panel.pending_review_block==item['pending']
                near(panel.probabilities,item['issued'],'issued')
                if item['shadow'] is not None:near(panel.shadow_probabilities,item['shadow'],'shadow')
                counts['issued']+=len(q)
                tar=item['search']; actual=panel.ranking
                assert (tar is None)==(actual is None)
                if tar is None:continue
                counts['histories']+=1
                assert tuple(actual['history_block_ids'])==tuple(tar['window'])
                assert actual['history_valid_rows']==tar['valid_rows']
                assert actual['neighborhood_size']==tar['count']
                assert tuple(actual['winner_state'])==tuple(tar['winner'])
                assert actual['strict']==tar['improves']
                near(actual['winner_loss'],tar['winner_loss'],'history_loss')
                near(actual['incumbent_loss'],tar['incumbent_loss'],'history_loss')
                if tar['states'] is not None:
                    ranked=h.neighborhood_losses(tuple(tar['incumbent']))
                    want={tuple(r['ids']):r['loss'] for r in tar['states']}
                    assert set(want)==set(ranked)
                    for s in want:near(ranked[s],want[s],'history_loss')
                    counts['candidate_losses']+=len(want)
    document=dict(status='PASS',counts=counts,maximum_absolute_error=max_error)
    print(json.dumps(document,indent=2))


if __name__=='__main__':main()
