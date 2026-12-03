"""Exact complete-telemetry comparisons of issued arrays and contract-reduced native scores."""
from collections import Counter
import gzip
import json
from pathlib import Path
import struct
import numpy as np
from check_ledgers import OUT,HERE,MODES,LAWS,CLOCKS,SEEDS,digest

def same(a,b):
    if isinstance(a,float):assert struct.pack('>d',a)==struct.pack('>d',b),(a,b)
    else:assert a==b,(a,b)

def main():
    count=Counter()
    for law in LAWS:
        with np.load(OUT/(law+'_complete.npz')) as source,gzip.open(OUT/(law+'_complete.jsonl.gz'),'rt') as ev:
            for s,line in zip(SEEDS,ev,strict=True):
                a=source[f'seed_{s}_probabilities'];w=source[f'seed_{s}_bank_weights'];trees=source[f'seed_{s}_tree_ids'];row=json.loads(line)
                assert w[:,0].tobytes()==w[:,1].tobytes();count['bank_weights']+=w[:,0].size
                for arms in [('cc','co','oc','oo'),('root_cc','root_oo'),('bank_cc','bank_oo')]:
                    first,*others=arms;i=MODES.index(first)
                    for m in others:
                        j=MODES.index(m);assert a[:,i].tobytes()==a[:,j].tobytes() and trees[:,i].tobytes()==trees[:,j].tobytes()
                        count['equal_probability_scalars']+=a[:,i].size
                        for d in CLOCKS:
                            ref=row['clocks'][str(d)]['policies'][first];comp=row['clocks'][str(d)]['policies'][m]
                            for category in ('rankings','progress','reviews','split_service','first_releases'):
                                for x,y in zip(ref[category],comp[category],strict=True):
                                    # JSON exposes extra absolute observed-score disclosures in observed-fit rankings.
                                    for k,v in x.items():
                                        if k in ('rank_objective','confirm_objective','raw_observed_incumbent_loss','raw_observed_winner_loss','raw_observed_parent_loss'):continue
                                        if k=='served_scores':
                                            for kk,vv in v.items():same(vv,y[k][kk]);count['first_release_scores']+=1
                                        else:same(v,y[k])
                                    count[category]+=1
    receipt=dict(status='PASS',controlled_sha256=digest(OUT/'controlled.json'),source_sha256=digest(Path(__file__)),counts=count,
                 comparison='Exact binary64 equality of native issued probabilities, bank weights and reduced numerical score fields on complete telemetry.')
    (HERE/'complete_parity.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(count)
if __name__=='__main__':main()
