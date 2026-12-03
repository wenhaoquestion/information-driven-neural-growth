"""Supplementary true expected hits conditional on the observed availability pattern and known hash."""
import hashlib
import json

import numpy as np

from analysis_common import CLOCKS,LAWS,MODES,OUT,SCENARIOS,SEEDS,write

STATE_BITS=np.array([[0,0],[1,0],[0,1],[1,1]],dtype=bool)
NAMES=('neither','north_only','south_only','both')


def hash_bands(seed):
    values=[int.from_bytes(hashlib.sha256(f'R20-mask|{seed}|{t}|{i}'.encode()).digest()[:8],'big') for t in range(24,216) for i in range(64)]
    return np.array(values,dtype=np.uint64).reshape(192,64)


def main():
    result=[];max_error=0.;bands={s:hash_bands(s) for s in SEEDS}
    with np.load(OUT/'issued_schedules.npz') as choices:
        for law in LAWS:
            for z in SCENARIOS:
                with np.load(OUT/f'{law}_{z}.npz') as cases:
                    for s in SEEDS:
                        get=lambda k:cases[f'seed_{s}_{k}'][24:]
                        theta,mask,actual=(get(k) for k in ('true_probabilities','visible_mask','label_states'))
                        ids=choices[f'{law}_{z}_{s}_assignments'][:,:,0]
                        maskclass=mask[...,0].astype(int)+2*mask[...,1].astype(int)
                        # Conditioning uses availability alone, excluding either observed reading's value.
                        supp=np.ones(theta.shape,dtype=bool)
                        if z in ('observed_north','hidden_south'):
                            driver=STATE_BITS[:,0 if z=='observed_north' else 1]
                            compatible=((bands[s][...,None]<np.where(driver,np.uint64(7*2**61),np.uint64(2**61)))==mask[...,1,None])
                            supp=compatible
                        assert np.take_along_axis(supp,actual[...,None],axis=-1).all()
                        v=theta*supp;posterior=v/v.sum(axis=-1,keepdims=True)
                        if z in ('random','complete'):max_error=max(max_error,float(abs(posterior-theta).max()))
                        hr=ids//2;right=ids%2
                        cond=np.broadcast_to(posterior[...,1:3].reshape((192,128)),(2,13,192,128))
                        base=np.broadcast_to(theta[...,1:3].reshape((192,128)),cond.shape)
                        conditional=np.take_along_axis(cond,ids,axis=-1);unconditional=np.take_along_axis(base,ids,axis=-1)
                        y=np.take_along_axis(np.broadcast_to(actual,ids.shape[:-1]+(64,)),hr,axis=-1)
                        chosen=np.take_along_axis(np.broadcast_to(maskclass,ids.shape[:-1]+(64,)),hr,axis=-1)
                        for k,name in enumerate(NAMES):
                            keep=chosen==k;counts=keep.sum(axis=(2,3));hits=(keep&(y==1+right)).sum(axis=(2,3))
                            expect=(keep*conditional).sum(axis=(2,3));raw=(keep*unconditional).sum(axis=(2,3))
                            for ci,d in enumerate(CLOCKS):
                                for mi,m in enumerate(MODES):
                                    result.append(dict(law=law,scenario=z,seed=s,delay=d,policy=m,mask=name,selected=int(counts[ci,mi]),
                                        latent_hits=int(hits[ci,mi]),unconditional_truth_on_selected_rows=float(raw[ci,mi]),
                                        expected_hits_given_availability_and_hash=float(expect[ci,mi])))
    assert max_error<1e-12
    write(OUT/'stratum_conditional_truth.csv',result)
    txt=dict(status='PASS',rows=len(result),max_abs_random_or_complete_probability_error=max_error,
             conditioning='Full-scored original exclusive schedules; true joint state probabilities renormalized on states that produce this mask under its actual hash. No observed reading value used. Model and schedule already fixed.')
    (OUT/'stratum_truth_verification.json').write_text(json.dumps(txt,indent=2)+'\n')


if __name__=='__main__':main()
