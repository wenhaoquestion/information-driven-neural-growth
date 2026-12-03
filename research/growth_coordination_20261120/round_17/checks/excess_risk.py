"""Population risk of original Round 17 states on the uniform signed cube."""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
from hashlib import file_digest, sha256
import io
from itertools import combinations
import json
import math
from pathlib import Path
import statistics
from time import perf_counter

import numpy as np

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'prototype/results'
WIDTH=12
PAIR=tuple(combinations(range(WIDTH),2))
TRIPLE=tuple(combinations(range(WIDTH),3))
OFFSETS=(-1.,-.5,.5,1.)
METRICS=('bayes','family','identity_optimum','deployed','amplitude','identity','family_gap','excess')


def sha(path):
    with path.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def mask(indices):
    return sum(1<<int(i) for i in indices)


@lru_cache(maxsize=None)
def support(row_masks):
    # Parity is a linear map from independent fair input bits. Every image has equal mass.
    outcomes={0}
    for bit in range(WIDTH+1):
        image=sum(((row>>bit)&1)<<j for j,row in enumerate(row_masks))
        if image and image not in outcomes:outcomes.update([p^image for p in outcomes])
    return tuple(sorted(outcomes))


def sigmoid(x):
    return 1/(1+np.exp(-x))


class Risk:
    def __init__(self,patterns,beta,anchor_coefficient):
        s=1-2*((np.asarray(patterns)[:,None]>>np.arange(6))&1)
        exo,main,old,true,anchor,child=s.T
        h=.4*exo+.65*main
        true_eta=h+old+beta*true;self.prob=sigmoid(true_eta)
        self.base=h+anchor_coefficient*anchor;self.child=child
        self.offset=float(np.mean(self.prob*self.base));self.target_moment=float(np.mean(self.prob*child))
        self.bayes=float(np.mean(np.logaddexp(0.,true_eta)-self.prob*true_eta))
        self.empty=self.evaluate(0.)
        self.opt_coef=self.minimum()
        self.opt_risk=self.evaluate(self.opt_coef)

    def evaluate(self,c):
        return float(np.mean(np.logaddexp(0.,self.base+c*self.child)))-self.offset-c*self.target_moment

    def derivative(self,c):
        return float(np.mean(sigmoid(self.base+c*self.child)*self.child))-self.target_moment

    def minimum(self):
        if self.derivative(-1.)>=0:return -1.
        if self.derivative(1.)<=0:return 1.
        if abs(self.derivative(0.))<2e-16:return 0.
        lo,hi=-1.,1.
        for _ in range(52):
            mid=(lo+hi)/2
            if self.derivative(mid)>0:hi=mid
            else:lo=mid
        return (lo+hi)/2


@lru_cache(maxsize=None)
def kernel(patterns,beta,anchor_coefficient):
    return Risk(patterns,beta,anchor_coefficient)


class Family:
    def __init__(self,main,old,true,beta,anchor,coeff,eligible):
        self.base_masks=(1<<WIDTH,1<<main,mask(old),mask(true),mask(anchor))
        self.beta=beta;self.coeff=coeff
        self.eligible=tuple(eligible)
        self.models={t:kernel(support((*self.base_masks,mask(t))),beta,coeff) for t in ((),*self.eligible)}
        self.bayes=self.models[()].bayes;self.empty=self.models[()].empty
        self.best=min([self.empty,*[self.models[t].opt_risk for t in self.eligible]])

    def assess(self,term,weight):
        if not term and weight!=0:raise ValueError('empty triple must carry zero coefficient')
        if not np.isfinite(weight) or abs(weight)>1:raise ValueError('invalid issued coefficient')
        m=self.models[term]
        d=m.evaluate(weight) if term else self.empty
        i=m.opt_risk if term else self.empty
        return dict(bayes=self.bayes,family=self.best,identity_optimum=i,deployed=d,
                    amplitude=d-i,identity=i-self.best,family_gap=self.best-self.bayes,excess=d-self.bayes)


def direct_fixture(main,old,true,beta,anchor,coefficient,eligible,term,weight):
    # A separate full-cube calculation uses a vectorized clipped Newton solve rather than bisection.
    z=np.where(((np.arange(1<<(WIDTH+1))[:,None]>>np.arange(WIDTH+1))&1)==0,1.,-1.)
    prod=lambda t:np.prod(z[:,t],axis=1) if t else np.ones(len(z))
    h=.4*z[:,WIDTH]+.65*z[:,main]
    target=sigmoid(h+prod(old)+beta*prod(true))
    base=h+coefficient*prod(anchor)
    soft=lambda eta:-np.mean(target*np.log(sigmoid(eta))+(1-target)*np.log1p(-sigmoid(eta)))
    b=float(soft(h+prod(old)+beta*prod(true)));empty=float(soft(base))
    opt={};coefs={}
    for t in eligible:
        signs=prod(t);c=0.
        for _ in range(25):
            p=sigmoid(base+c*signs)
            candidate=float(np.clip(c-np.mean((p-target)*signs)/np.mean(p*(1-p)),-1.,1.))
            if abs(candidate-c)<1e-14:break
            c=candidate
        opt[t]=float(soft(base+c*signs));coefs[t]=c
    f=min([empty,*opt.values()]);i=opt[term] if term else empty;d=float(soft(base+weight*prod(term))) if term else empty
    return dict(bayes=b,family=f,identity_optimum=i,deployed=d,amplitude=d-i,identity=i-f,family_gap=f-b,excess=d-b),coefs


def fixture():
    cases=[('warm_empty',(1,2),1.,0.,(),0.),('weak_signal_empty',(1,2),1.,-.25,(),0.),
           ('wrong_triple',(1,2),1.,-.25,(3,4,5),.5),('off_grid',(1,2),1.,-.625,(1,2,3),-.5),
           ('wrong_sign_and_wrong_anchor',(2,7),-.5,-.625,(1,2,3),.3)]
    rows=[];worst=0.
    for name,anchor,c,beta,t,coef in cases:
        fam=Family(0,(1,2),(1,2,3),beta,anchor,c,TRIPLE)
        ours=fam.assess(t,coef)
        direct,coefs=direct_fixture(0,(1,2),(1,2,3),beta,anchor,c,TRIPLE,t,coef)
        err=max(abs(ours[k]-direct[k]) for k in METRICS);worst=max(worst,err)
        coef_error=max(abs(fam.models[term].opt_coef-coefs[term]) for term in TRIPLE)
        assert err<2e-13 and coef_error<2e-12
        assert min(ours[k] for k in ('amplitude','identity','family_gap'))> -2e-13
        assert abs(ours['excess']-sum(ours[k] for k in ('amplitude','identity','family_gap')))<1e-15
        rows.append(dict(case=name,served= t,issued_coefficient=coef,opt_coefficient=fam.models[t].opt_coef if t else None,
            costs_per_block={k:64*ours[k] for k in ('amplitude','identity','family_gap','excess')},
            max_exhaustive_error=err,max_coefficient_error=coef_error))
    assert rows[1]['costs_per_block']['identity']>0 and rows[2]['costs_per_block']['amplitude']>0
    assert rows[4]['opt_coefficient']<0<rows[4]['issued_coefficient'] and rows[4]['costs_per_block']['family_gap']>0
    return dict(scope='Designed states on all 8192 equally likely sign and exogenous configurations, without experimental labels.',
                tuples_checked_per_case=len(TRIPLE),maximum_risk_difference=worst,cases=rows)


PHYSICAL=((),*PAIR,*TRIPLE)
ARMS=('coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','named_h1','named_h8')
LAWS=('weak','medium','strong','pulse','stationary')
PHASES={'all':(24,216),'stable':(24,56),'changed':(56,216),'first16':(56,72),'late':(72,216)}
FIELDS=('bases','feature_masks','exogenous_signs','valid','true_probabilities','true_anchor_ids',
        'true_residual_tuple_ids','true_residual_coefficients','anchor_ids','residual_tuple_ids',
        'residual_coefficients','probabilities','nominee_tuple_ids','nominee_coefficients',
        'shadow_probabilities','review_origins','shadow_indices')
CONTRASTS=(('fitted_h8','coarse_h8'),('fitted_h1','coarse_h1'),('fitted_h8','fitted_h1'),
           ('coarse_h8','coarse_h1'),('fine_h8','coarse_h8'),('named_h8','fitted_h8'),('named_h8','named_h1'))
T23=2.0686576104190406


def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)


def mean_limits(x):
    mean=float(np.mean(x));radius=T23*float(np.std(x,ddof=1))/math.sqrt(len(x))
    return mean,mean-radius,mean+radius


def load_seed(archive,meta):
    result={}
    for k in FIELDS:
        a=archive[f"seed_{meta['seed']}_{k}"]
        assert sha256(np.ascontiguousarray(a).view('u1')).hexdigest()==meta['array_sha256'][k]
        result[k]=a
    return result


def signed_anchor(index):
    if index==0:return (),0.
    assert 1<=index<=4*len(PAIR)
    return PAIR[(index-1)//4],OFFSETS[(index-1)%4]


def observe_error(receipt,key,actual,expected):
    if not actual.size:return
    e=float(np.max(np.abs(actual-expected)))
    assert np.isfinite(e) and e<2e-14,(key,e)
    receipt[key]=max(e,receipt.get(key,0.))


def audit_seed(data,meta,layout,writer,receipt):
    seed,law=meta['seed'],meta['law']
    coords=meta['coordinates'];main=coords['main']
    truth=tuple(sorted(coords[k] for k in ('A','B','C')))
    u=tuple(sorted(coords[k] for k in ('A','B')))
    xid=PHYSICAL.index(truth)
    assert xid==meta['named_tuple_id'] and signed_anchor(meta['U'])==(u,1.)
    bits=data['feature_masks'];z=np.where(((bits[:,:,None]>>np.arange(WIDTH))&1)==1,1,-1).astype('i1')
    @lru_cache(None)
    def column(term):
        if not term:return np.ones(bits.shape,dtype='i1')
        return np.prod(z[:,:,term],axis=2,dtype='i1')
    assert bits.shape==(216,64) and data['valid'].all() and np.all(data['true_anchor_ids']==meta['U'])
    base_eta=.4*data['exogenous_signs']+.65*z[:,:,main]
    observe_error(receipt,'max_base_probability_error',data['bases'],sigmoid(base_eta))
    beta=data['true_residual_coefficients']
    expected_beta=np.zeros(216)
    expected_beta[56:72 if law=='pulse' else 216]={'weak':-.25,'medium':-.625,'strong':-1.,'pulse':-.625,'stationary':0.}[law]
    assert np.array_equal(beta,expected_beta) and np.array_equal(data['true_residual_tuple_ids'],np.where(beta!=0,xid,0))
    observe_error(receipt,'max_true_probability_error',data['true_probabilities'],sigmoid(base_eta+column(u)+beta[:,None]*column(truth)))

    @lru_cache(None)
    def family(a,b,named):
        term,weight=signed_anchor(a)
        return Family(main,u,truth,b,term,weight,(truth,) if named else TRIPLE)

    @lru_cache(None)
    def block_metrics(a,b,named,tid,w):
        assert tid==0 or len(PHYSICAL[tid])==3
        fam=family(a,b,named)
        values=fam.assess(PHYSICAL[tid],w)
        return tuple(64*values[k] for k in METRICS)

    rows=[];ii=np.arange(216)
    for ci,delay in enumerate(layout['delays']):
        for arm in ARMS:
            mi=layout['policies'].index(arm);gi=layout['search_policies'].index(arm)
            anchors=data['anchor_ids'][ci,mi];anchor=int(anchors[24]);assert np.all(anchors[24:]==anchor)
            aterm,aw=signed_anchor(anchor);base=base_eta+aw*column(aterm)
            opened=data['nominee_tuple_ids'][ci,gi]>=0
            assert np.array_equal(opened,(data['review_origins'][ci,gi]==ii)&(data['shadow_indices'][ci,gi]==1))
            assert not np.any(opened[:24])
            named=arm.startswith('named')
            streams=(('served',ii>=24,data['residual_tuple_ids'][ci,mi],data['residual_coefficients'][ci,mi],data['probabilities'][ci,mi]),
                     ('nominee',opened,data['nominee_tuple_ids'][ci,gi],data['nominee_coefficients'][ci,gi],data['shadow_probabilities'][ci,gi]))
            for kind,selected,ids,weights,recorded in streams:
                tt=np.flatnonzero(selected);eta=base[tt].copy()
                assert np.all(np.isfinite(weights[tt])) and np.all((ids[tt]==0)|(ids[tt]>=67))
                if named:assert np.all((ids[tt]==0)|(ids[tt]==xid))
                if kind=='nominee':assert np.all(np.isnan(weights[~selected]))
                for physical_id in set(ids[tt])-{0}:
                    j=ids[tt]==physical_id
                    eta[j]+=weights[tt[j],None]*column(PHYSICAL[physical_id])[tt[j]]
                observe_error(receipt,'max_'+kind+'_probability_error',recorded[tt],sigmoid(eta))
                vals=np.zeros((216,len(METRICS)))
                for t in tt:
                    tid=int(ids[t]);w=float(weights[t]);b=float(beta[t])
                    m=block_metrics(anchor,b,named,tid,w);vals[t]=m
                    writer.writerow((law,seed,delay,arm,int(t),kind,anchor,xid,b,tid,w,*m))
                receipt[kind+'_issues']=receipt.get(kind+'_issues',0)+len(tt)
                if len(tt):
                    gap=np.abs(vals[tt,-1]-vals[tt,4:7].sum(axis=1))
                    receipt['max_additive_residual_per_block']=max(float(gap.max()),receipt.get('max_additive_residual_per_block',0.))
                    least=float(vals[tt,4:7].min())
                    receipt['smallest_component_per_block']=min(least,receipt.get('smallest_component_per_block',0.))
                    receipt['negative_components_below_minus_1e-10']+=int(np.sum(vals[tt,4:7]<-1e-10))
                for phase,(start,end) in PHASES.items():
                    current=(ii>=start)&(ii<end)
                    active=current&(beta!=0);sel=current&selected
                    totals=vals[sel].sum(axis=0)
                    rows.append(dict(law=law,seed=seed,delay=delay,arm=arm,kind=kind,phase=phase,
                        blocks=int(sel.sum()),active_opportunity_blocks=int(active.sum()),
                        observed_active_blocks=int((sel&active).sum()),correct_active_blocks=int((sel&active&(ids==xid)).sum()),
                        named_tuple_blocks=int((sel&(ids==xid)).sum()),wrong_anchor=int(anchor!=meta['U']),
                        **dict(zip(METRICS,totals,strict=True))))
    return rows


def summaries(seed_rows):
    by=defaultdict(dict)
    for r in seed_rows:
        g=tuple(r[k] for k in ('law','delay','arm','kind','phase'));by[g][r['seed']]=r
    aggregate=[];paired=[]
    for (law,d,arm,kind,phase),group in by.items():
        assert sorted(group)==list(range(91700,91724));values=list(group.values())
        denom=sum(r['active_opportunity_blocks']>0 for r in values)
        aggregate.append(dict(law=law,delay=d,arm=arm,kind=kind,phase=phase,seeds=len(group),
            observed_blocks=sum(r['blocks'] for r in values),seeds_with_active_truth=denom,
            never_selected_while_active=sum(r['active_opportunity_blocks']>0 and r['correct_active_blocks']==0 for r in values),
            never_selected_nominal_tuple=sum(r['named_tuple_blocks']==0 for r in values),
            wrong_anchor_seeds=sum(r['wrong_anchor'] for r in values),
            **{k+suffix:n for k in METRICS for suffix,n in zip(('_mean','_lo','_hi'),mean_limits([r[k] for r in values]))}))
    for law in LAWS:
        for d in (2,1):
            for phase in PHASES:
                for arm,ref in CONTRASTS:
                    a=by[law,d,arm,'served',phase];b=by[law,d,ref,'served',phase]
                    vs={k:np.array([a[s][k]-b[s][k] for s in sorted(a)]) for k in METRICS}
                    paired.append(dict(law=law,delay=d,phase=phase,arm=arm,reference=ref,n=len(a),
                        lower=int(np.sum(vs['excess']<-1e-10)),equal=int(np.sum(np.abs(vs['excess'])<=1e-10)),
                        higher=int(np.sum(vs['excess']>1e-10)),
                        **{k+suffix:n for k in ('amplitude','identity','family_gap','excess') for suffix,n in zip(('_mean','_lo','_hi'),mean_limits(vs[k]))}))
    return aggregate,paired


def run_archive():
    manifest_path=DATA/'controlled.json';manifest=json.loads(manifest_path.read_text())
    assert sha(manifest_path)==json.loads((DATA/'runtime.json').read_text())['controlled_sha256']
    assert tuple(manifest['laws'])==LAWS and manifest['delays']==[2,1] and manifest['block_rows']==64
    assert [tuple(x or ()) for x in manifest['physical_terms']]==list(PHYSICAL)
    assert [tuple(x or ()) for x in manifest['pair_entries']]==[()]+[(*t,c) for t in PAIR for c in OFFSETS]
    receipt=dict(manifest_sha256=sha(manifest_path),source_archives={},negative_components_below_minus_1e_10_note='threshold is -1e-10 nats per 64-case block')
    receipt['negative_components_below_minus_1e-10']=0
    rows=[];issues=HERE/'excess_risk.issues.csv.gz'
    with issues.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=4) as gz,io.TextIOWrapper(gz,newline='') as f:
        writer=csv.writer(f);writer.writerow(('law','seed','delay','arm','issue','kind','anchor_id','named_tuple_id','true_coefficient',
                                             'physical_tuple_id','coefficient',*METRICS))
        for law in LAWS:
            condition=manifest['conditions'][law];path=DATA/condition['archive']
            assert sha(path)==manifest['ledgers'][path.name];receipt['source_archives'][path.name]=manifest['ledgers'][path.name]
            with np.load(path,allow_pickle=False) as archive:
                for meta in condition['seeds']:
                    rows.extend(audit_seed(load_seed(archive,meta),meta,manifest,writer,receipt))
            print(law,'verified',flush=True)
    assert receipt['served_issues']==5*24*2*7*192 and receipt['negative_components_below_minus_1e-10']==0
    assert receipt['max_additive_residual_per_block']<1e-12
    aggregate,paired=summaries(rows)
    write_csv(HERE/'excess_risk.seeds.csv',rows);write_csv(HERE/'excess_risk.means.csv',aggregate);write_csv(HERE/'excess_risk.paired.csv',paired)
    counts=Counter()
    with gzip.open(issues,'rt',newline='') as f:
        for r in csv.DictReader(f):counts[r['kind']]+=1
    assert counts=={'served':receipt['served_issues'],'nominee':receipt['nominee_issues']}
    receipt['outputs']={name:sha(HERE/name) for name in ('excess_risk.issues.csv.gz','excess_risk.seeds.csv','excess_risk.means.csv','excess_risk.paired.csv','excess_risk.fixture.json')}
    receipt['units']='Cumulative population nats over 64 cases per selected issue. Marginal and paired intervals use 24 seed totals and t(23).'
    (HERE/'excess_risk.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=1))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    if args.fixture:
        rr=fixture();(HERE/'excess_risk.fixture.json').write_text(json.dumps(rr,indent=2)+'\n');print(json.dumps(rr,indent=1))
    else:
        run_archive()
