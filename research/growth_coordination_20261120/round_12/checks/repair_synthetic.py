"""Audit R12 issue receipts and downstream replacement effects. Fits no policies."""
from collections import Counter
from hashlib import file_digest
from itertools import combinations
import json
import math
from pathlib import Path
import statistics as stats

import numpy as np

from repair_identity import attribute

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'prototype'/'results'
SEEDS=list(range(91200,91224))
WARM, ONSET, END, WIDTH = 24,56,216,12
ENTRIES=[None]+[[i,j,d] for i,j in combinations(range(WIDTH),2) for d in (-1.,-.5,.5,1.)]
ARMS=('replaceable','permanent')
TOL=1e-8


def digest(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def sign_counts(vals):
    return dict(negative=sum(x< -TOL for x in vals),tie=sum(abs(x)<=TOL for x in vals),positive=sum(x>TOL for x in vals))


def paired(vals):
    mean=stats.mean(vals)
    hw=1.96*stats.stdev(vals)/math.sqrt(len(vals))
    return dict(n=len(vals),mean=mean,mc95=[mean-hw,mean+hw],**sign_counts(vals))


def evidence_losses(p,y,valid):
    return np.where(valid,np.where(y,-np.log(p),-np.log1p(-p)),0.).sum(axis=-1)


def audit_seed(ledger,row,release):
    get=lambda k:ledger[f"seed_{row['seed']}_{k}"]
    q, masks, y, valid=(get(k) for k in ('bases','feature_masks','labels','valid'))
    issued, incumbent, nominee, shadow=(get(k) for k in ('probabilities','incumbent_ids','nominee_ids','shadow_probabilities'))
    assert q.shape==(END,64) and valid.all()
    lod=np.log(q)-np.log1p(-q)
    occupied=incumbent[:,[release['policies'].index(a) for a in ARMS]]
    used_ids=set(np.unique(occupied))|set(np.unique(nominee))
    used_ids.discard(-1)
    probs={}; losses={}
    for entry_id in used_ids:
        entry=ENTRIES[entry_id]
        eta=lod
        if entry is not None:
            a,b,d=entry
            parity=1-2*(((masks>>a)^(masks>>b))&1).astype('int8')
            eta=lod+d*parity
        probs[entry_id]=q if entry is None else 1/(1+np.exp(-eta))
        losses[entry_id]=np.where(valid,np.logaddexp(0.,np.where(y,-eta,eta)),0.).sum(axis=1)
    decoded=[{k:float(v[t]) for k,v in losses.items()} for t in range(END)]
    output={}
    for ci,delay in enumerate(release['delays']):
        clock=row['clocks'][str(delay)]
        gates={}; paths={}; charged={}; primary={}
        for mi,arm in enumerate(ARMS):
            pi=release['policies'].index(arm); si=release['search_policies'].index(arm)
            ids=occupied[ci,mi]; paths[arm]=ids
            issued_p=issued[ci,pi]
            for k in set(ids):
                match=ids==k
                assert np.allclose(issued_p[match],probs[k][match],rtol=0,atol=3e-15)
            primary[arm]=evidence_losses(issued_p,y,valid)
            checks=[]
            every=clock['search'][arm]['reviews']
            openings=np.flatnonzero(nominee[ci,si]>=0)
            assert [int(t) for t in openings]==[v['block_id'] for v in every]
            assert all(b-a>=delay for a,b in zip(openings,openings[1:]))
            for t,v in zip(openings,every,strict=True):
                t=int(t); old=int(ids[t]); new=int(nominee[ci,si,t]); cash=t+delay
                assert (old,new)==(v['incumbent_id'],v['nominee_id'])
                assert np.allclose(shadow[ci,si,t],probs[new][t],atol=3e-15,rtol=0)
                gain=float(evidence_losses(issued_p[t],y[t],valid[t])-evidence_losses(shadow[ci,si,t],y[t],valid[t]))
                assert abs(gain-(decoded[t][old]-decoded[t][new]))<1e-10 and abs(gain-v['gain'])<1e-10
                assert (gain>=math.log(10) and valid[t].any())==v['qualified']
                assert v['terminal']==(cash>=END)
                assert v['release_before_issue']==(cash if cash<END else None)
                assert v['installed']==(v['qualified'] and cash<END)
                assert v['effective_issue_id']==(cash if v['installed'] else None)
                if v['qualified']:
                    checks.append(dict(original=t,issue=cash if cash<END else None,old=old,new=new,validation_gain=gain,
                                       validation_valid=int(valid[t].sum())))
            transitions=(np.flatnonzero(np.diff(ids))+1).tolist()
            assert transitions==[c['issue'] for c in checks if c['issue'] is not None]
            gates[arm]=checks
            work=clock['policies'][arm]['work']; w=work['scored']
            live=END-WARM
            if arm=='permanent' and transitions:
                live=transitions[0]-delay-WARM
            expected={'score_release_blocks':live,'score_pair_products':live*64*66,
                      'score_valid_expert_rows':live*64*265,'score_projection_terms':live*64*2*66,
                      'score_offset_log_losses':live*64*4,'reviews':len(openings),'nominations':len(openings),
                      'shadow_rows':len(openings)*64,'shadow_pair_products':int((nominee[ci,si,WARM:]>0).sum())*64,
                      'served_pair_products':int((ids[WARM:]>0).sum())*64,'installations':len(transitions)}
            for k,value in expected.items():
                assert w[k]==value,(arm,k,w[k],value)
            charged[arm]={**expected,**{k:w[k] for k in ('rank_calls','rank_entries','pending_payload_bytes_written')},
                          'retained_numeric_bytes_at_settlement':work['state_array_bytes'],
                          'peak_numeric_bytes':work['peak_state_array_bytes']}
        s,perm=(paths[a] for a in ARMS)
        first=next((e for e in gates['permanent'] if e['issue'] is not None),None)
        assert first==next((e for e in gates['replaceable'] if e['issue'] is not None),None)
        equal_end=first['issue']+1 if first else END
        assert np.array_equal(issued[ci,release['policies'].index('replaceable'),:equal_end],
                              issued[ci,release['policies'].index('permanent'),:equal_end])
        primary_total, events=attribute(decoded[WARM:],s[WARM:].tolist(),perm[WARM:].tolist())
        delta=primary['replaceable']-primary['permanent']
        assert abs(primary_total-delta[WARM:].sum())<TOL
        assert abs(primary_total-clock['contrasts']['replaceable_minus_permanent']['loss']['all'])<TOL
        installed=[e for e in gates['replaceable'] if e['issue'] is not None]
        for n,(e,gate) in enumerate(zip(events,installed[1:],strict=True)):
            start=e.pop('start')+WARM; stop=installed[n+2]['issue'] if n+2<len(installed) else END
            assert start==gate['issue'] and e['old']==gate['old'] and e['new']==gate['new']
            d=losses[e['new']][start:]-losses[e['old']][start:]
            cumulative=np.cumsum(d); negative=np.flatnonzero(cumulative< -TOL)
            target = row['post_true_entries'] if start>=ONSET else [row['old_entry']]
            e.update(**{k:v for k,v in gate.items() if k not in ('old','new')},
                     new_correct=e['new'] in target,old_correct=e['old'] in target,
                     comparison_stop_exclusive=stop,suffix_valid=int(valid[start:].sum()),
                     until_next_valid=int(valid[start:stop].sum()),first_future_negative=(start+int(negative[0]) if len(negative) else None),
                     first_effective_block_delta=float(d[0]))
        after=np.arange(END)>=ONSET; scored=np.arange(END)>=WARM; different=s!=perm
        assert np.all(abs(delta[~different])<TOL)
        terminal=[e for e in gates['replaceable'] if e['issue'] is None]
        target_hits=np.flatnonzero((s==row['target_entry'])&after)
        output[str(delay)]=dict(initial_truth_entry=row['old_entry'],new_target_entry=row['target_entry'],
            post_generating_entries=row['post_true_entries'],shared_first_install=first,
            repairs_after_first=events,terminal_qualified_zero_exposure=terminal,
            primary_nats=primary_total,pre_onset_nats=float(delta[WARM:ONSET].sum()),post_onset_nats=float(delta[ONSET:].sum()),
            differing_blocks=int((different&scored).sum()),differing_valid_rows=int(valid[different&scored].sum()),
            first_target_delay=(int(target_hits[0]-ONSET) if len(target_hits) else None),
            target_service_post_blocks=int(((s==row['target_entry'])&after).sum()),costs=charged)
    return output


def summarize(rows):
    changes=[e for r in rows for e in r['repairs_after_first']]
    costs={a:{k:stats.mean(r['costs'][a][k] for r in rows) for k in rows[0]['costs'][a]} for a in ARMS}
    by_correct={}
    for e in changes:
        label=('correct' if e['old_correct'] else 'other')+'_to_'+('correct' if e['new_correct'] else 'other')
        c=by_correct.setdefault(label,Counter())
        c['n']+=1; c['suffix_total']+=e['suffix']; c['until_next_total']+=e['until_next']
    late=[e for e in changes if e['issue']>=END-4]
    experienced=[r['primary_nats'] for r in rows if r['differing_blocks']]
    return dict(primary=paired([r['primary_nats'] for r in rows]),pre_onset_mean=stats.mean(r['pre_onset_nats'] for r in rows),
                post_onset_mean=stats.mean(r['post_onset_nats'] for r in rows),
                seeds_without_changed_service=sum(not r['differing_blocks'] for r in rows),differing_blocks=sum(r['differing_blocks'] for r in rows),
                differing_rows=sum(r['differing_valid_rows'] for r in rows),mean_given_differing_service=stats.mean(experienced) if experienced else None,
                first_target_delays=[r['first_target_delay'] for r in rows],target_blocks=sum(r['target_service_post_blocks'] for r in rows),
                changes=len(changes),suffix_signs=sign_counts([e['suffix'] for e in changes]),until_next_signs=sign_counts([e['until_next'] for e in changes]),
                changed_never_ahead=sum(e['first_future_negative'] is None for e in changes),
                ever_ahead_but_ends_behind=sum(e['first_future_negative'] is not None and e['suffix']>TOL for e in changes),
                validated_positive_but_suffix_harmful=sum(e['suffix']>TOL for e in changes),
                validation_gain_sum=sum(e['validation_gain'] for e in changes),sum_suffix=sum(e['suffix'] for e in changes),
                changes_in_final_four_issues=len(late),final_four_change_suffix_total=sum(e['suffix'] for e in late),
                qualified_terminal_without_service=sum(len(r['terminal_qualified_zero_exposure']) for r in rows),
                by_correctness=by_correct,mean_scored_work=costs)


def main():
    path=DATA/'controlled.json'; release=json.loads(path.read_text()); assert release['entries']==ENTRIES and release['seeds']==SEEDS
    seed_data={}; summaries={}
    for law in release['laws']:
        archive=DATA/(law+'.npz'); assert digest(archive)==release['ledgers'][archive.name]
        with np.load(archive,allow_pickle=False) as ledger:
            seed_data[law]={row['seed']:audit_seed(ledger,row,release) for row in release['conditions'][law]['seeds']}
        summaries[law]={str(delay):summarize([r[str(delay)] for r in seed_data[law].values()]) for delay in release['delays']}
        for delay,part in summaries[law].items():
            print(law,delay,part['primary'],part['changes'],part['suffix_signs'],part['differing_rows'],flush=True)
    report=dict(protocol_sha256=digest(HERE/'repair_attribution.md'),algebra_sha256=digest(HERE/'repair_identity.py'),
                release_sha256=digest(path),ledger_sha256=release['ledgers'],
                definitions='Time is zero-based global issue block. Each later repair compares its new entry to its predecessor through the end, with fixed originally issued base. Positive primary/suffix loss favors retaining. A qualifying terminal review has zero issue exposure. Final-four is a descriptive one-score-half-life window.',
                law_clock_summary=summaries,seed_issues=seed_data)
    (HERE/'repair_synthetic.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
