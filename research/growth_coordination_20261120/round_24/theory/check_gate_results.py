"""Read-only reconciliation of original Round 24 controlled review and first-service records."""
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
import argparse
import gzip
import json
from math import log
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]/'prototype'
RESULTS = ROOT/'results'
STEMS = ('interaction_d2','interaction_d1','main_effect_d2','stationary_d2')
MANIFEST_SHA256 = 'e8a60787e76f3a57969d4d302d9d336dbc701ffc5ddc94eb8643cfeac6a3b2f5'
REL = {'ti':('I','T'),'tr':('R','T'),'ts0':('S0','T'),'ts1':('S1','T'),'ri':('I','R')}
FIELDS = ('released_labels','true_a','residual_state_ids','role_state_ids','role_a_probabilities','forecast_hash')
COSTS = ('structural_candidates','pair_fits','historical_grid_values','candidate_objective_rows',
         'shadow_role_rows','distinct_shadow_score_rows','review_loss_slots')


def digest_file(p):
    with p.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def phase(s):
    return 'stable' if s+3<56 else 'mixed' if s<56 else 'changed'


def classify(tab,gains):
    fails = [k for k in ('ti','tr','ts0','ts1') if gains[k] is not None and
             gains[k] < log(20 if k=='ti' else 10)]
    role='T' if gains['ti'] is not None and not fails else 'R' if gains['ri']>=log(20) else 'I'
    tab['reviews']+=1
    tab[role]+=1
    if 'ti' not in fails:
        tab['pass_i']+=1
        if 'tr' not in fails:
            tab['pass_i_r']+=1
            tab['and'.join(fails) or 'passed']+=1
    return role,fails


def audit_seed(man,record,arrays,counts,first,cost,maxerr,examples):
    law=record['law']
    seed,lag=record['seed'],record['delay']
    y=arrays['released_labels'][:,:,0]
    state_ids=arrays['residual_state_ids']
    roles=man['roles']
    states=record['residual_states']
    assert y.shape==(216,64)
    for arm in ('direct','staged','fixed_pair','bank'):
        ev=record['policies'][arm]
        w=ev['work']['scored']
        for k in COSTS:
            if arm!='bank':
                cost[arm,k]+=w[k]
        if arm=='bank':
            cost[arm,'expert_rows']+=w['bank_expert_rows_issued']
        if arm not in ('direct','staged'):
            continue
        ap=man['role_policies'].index(arm)
        ids=state_ids[man['residual_policies'].index(arm)]
        sr=arrays['role_state_ids'][ap]
        probs=arrays['role_a_probabilities'][ap]
        fhash=arrays['forecast_hash'][man['policies'].index(arm)]
        openings={e['block_id']:e for e in ev['openings']}
        service={e['review_origin']:e for e in ev['first_service']}
        assert list(openings)==list(range(24,216,3+lag))
        attempts=[]
        for e in ev['reviews']:
            s=e['origin']
            origin=e['review_origin']
            assert origin==s
            o=openings[s]
            st=e['role_states']
            assert st['I']==o['incumbent_state'] and st.get('T')==o['challenger_state']
            axes=lambda state: None if state is None else tuple(state[0])
            inc,target=axes(st['I']),axes(st.get('T'))
            jump=inc==() and target is not None and len(target)==2
            truepair=target==(0,1)
            tags=('all',phase(s),'target01' if truepair else 'other')
            if jump:
                assert axes(st['S0'])==(target[0],) and axes(st['S1'])==(target[1],)
            assert e['issued_issue_ids']==list(range(s,min(s+4,216)))
            labels=y[e['issued_issue_ids']]
            assert e['cumulative_known_a']==int((labels>=0).sum())
            losses={}
            for ir,role in enumerate(roles):
                state=st.get(role)
                blocks=e['issued_issue_ids']
                if state is None:
                    assert np.all(sr[ir,blocks]==-1)
                    continue
                loss=0.
                for t in blocks:
                    assert sr[ir,t]>=0 and states[sr[ir,t]]==state
                    p=probs[ir,t]
                    assert np.all(np.isfinite(p))
                    loss+=float(-np.log1p(-p[y[t]==0]).sum())+float(-np.log(p[y[t]==1]).sum())
                losses[role]=loss
                maxerr[0]=max(maxerr[0],abs(e['role_losses'][role]-loss))
            gains={k:losses[a]-losses[b] if a in losses and b in losses else None for k,(a,b) in REL.items()}
            for k,v in gains.items():
                if v is None:
                    assert e['gains'][k] is None
                else:
                    maxerr[0]=max(maxerr[0],abs(e['gains'][k]-v))
            full=e['panels_used']==4
            regular=not e['terminal']
            assert full==(e['reason']=='four_releases') and (not regular or full)
            tab=counts[arm,'whole']
            tab['openings']+=1
            tab['ordinary' if regular else 'terminal_full' if full else 'terminal_partial']+=1
            if full:
                flow=Counter()
                role,fails=classify(flow,gains)
                assert e['vetoes']==fails and role==e['decision_role']
            else:
                assert e['decision_role']=='censored' and not e['vetoes']
            if regular:
                nxt=s+3+lag
                f=service[s]
                assert e['effective_issue']==f['effective_issue']==nxt and f['state_id']==ids[nxt]
                assert f['state']==states[ids[nxt]]==e['post_state']==st[role]
                assert f['forecast_hash']==fhash[nxt].tobytes().hex()
                assert e['installed_role']==(role if role in ('R','T') else None)
            else:
                assert s not in service and e['effective_issue'] is None and e['installed_role'] is None
            if target is not None:
                attempts.append((s,target,e['decision_role'],regular,jump))
            if not jump:
                continue
            for tag in tags:
                stat=counts[arm,'jump_'+tag]
                if regular:
                    stat.update(flow)
                else:
                    stat['terminal_full' if full else 'terminal_partial']+=1
            if regular and role=='T' and (law!='interaction' or target!=(0,1)):
                counts[arm,'other_installs'][(seed,s,e['effective_issue'],target)]+=1
            if regular and gains['ti']>=log(20) and gains['tr']>=log(10) and role!='T':
                first_pair=next(((u,states[ids[u]][0]) for u in range(nxt,216) if len(states[ids[u]][0])==2),None)
                examples.append((seed,s,target,tuple(fails),role,tuple(round(gains[k],6) for k in REL),first_pair))
            if regular:
                # Whether any comparator agreed with the generating marginal on every visible case.
                panels=e['issued_issue_ids']
                visible=labels>=0
                actual=arrays['true_a'][panels][visible]
                eq=any(np.allclose(probs[roles.index(r),panels][visible],actual,rtol=0,atol=1e-12)
                       for r in ('I','R','S0','S1'))
                counts[arm,'jump_all']['any_matched_generator']+=int(eq)
        assert len(openings)==len(ev['reviews'])
        served=[tuple(states[k][0]) for k in ids]
        assert all(len(earlier)<=len(later) for earlier,later in zip(served[24:],served[25:]))
        for name,ps,qs,start in [
                ('any',lambda t: len(t)==2,lambda t:len(t)==2,24),
                ('target01',lambda t:t==(0,1),lambda t:t==(0,1),24),
                ('post_target01',lambda t:t==(0,1),lambda t:t==(0,1),56),
                ('post_any',lambda t:len(t)==2,lambda t:len(t)==2,56)]:
            stat=first[arm,name]
            stat['seeds']+=1
            tries=[(s,t,role) for s,t,role,reg,jump in attempts if reg and s>=start and ps(t)]
            if tries:
                stat['attempt']+=1
                stat['first_'+tries[0][2]]+=1
                stat['eventual_after_trial']+=int(any(qs(t) for t in served[tries[0][0]:]))
                if tries[0][2]!='T':
                    stat['later_after_first_failure']+=int(any(qs(t) for t in served[tries[0][0]:]))
            stat['ever_served']+=int(any(qs(t) for t in served[start:]))
            stat['at_start']+=int(qs(served[start]))
            stat['end']+=int(qs(served[-1]))
        counts[arm,'whole']['seeds_with_nonplanted_pair']+=int(any(len(t)==2 and t!=(0,1) for t in served[24:]))
        # A first structural attempt at either stump or pair in a stationary reference phase.
        tries=[v for v in attempts if v[3]]
        if tries:
            counts[arm,'whole']['first_expand_attempt']+=1
            counts[arm,'whole']['first_expand_T']+=int(tries[0][2]=='T')
        counts[arm,'whole']['ever_structure']+=int(any(t for t in served[24:]))


def run(stem,man,runtime):
    item=man['conditions'][stem]
    npz,gz=RESULTS/item['archive'],RESULTS/item['events']
    for fn,table in [(npz,'ledgers'),(gz,'event_ledgers')]:
        assert digest_file(fn)==man[table][fn.name]
    counts,first,cost=defaultdict(Counter),defaultdict(Counter),Counter()
    error=[0.]
    veto_examples=[]
    with np.load(npz,allow_pickle=False) as arch, gzip.open(gz,'rt') as src:
        for expected,line in zip(item['seeds'],src,strict=True):
            rec=json.loads(line)
            seed=expected['seed']
            assert (rec['seed'],rec['law'],rec['delay'])==(seed,item['law'],item['delay'])
            assert rec['array_sha256']==expected['array_sha256']
            arrays={k:arch[f'seed_{seed}_{k}'] for k in FIELDS}
            for k,arr in arrays.items():
                assert sha256(np.ascontiguousarray(arr).view('u1')).hexdigest()==rec['array_sha256'][k]
            audit_seed(man,rec,arrays,counts,first,cost,error,veto_examples)
    assert error[0]<1e-8
    for mode in ('direct','staged','fixed_pair','bank'):
        entries=[r['policies'][mode] for r in runtime['streams']
                 if r['law']==item['law'] and r['delay']==item['delay']]
        assert len(entries)==24
        cost[mode,'scored_seconds']=sum(sum(e[k] for k in ('scored_issue_ns','scored_release_ns','terminal_release_ns'))
                                        for e in entries)/1e9
    print(stem,'maximum original gain/loss reconstruction error',error[0])
    print('binding component vetoes, including next pair service',veto_examples)
    for k,stats in sorted(counts.items()):
        print(*k,dict(stats))
    for k,stats in sorted(first.items()):
        print(*k,dict(stats))
    for arm in ('bank','staged','direct','fixed_pair'):
        print('cost',arm,{k:v for (m,k),v in cost.items() if m==arm})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stem',choices=STEMS)
    args=parser.parse_args()
    manifest=RESULTS/'controlled.json'
    assert digest_file(manifest)==MANIFEST_SHA256
    man=json.loads(manifest.read_text())
    runtime=json.loads((RESULTS/'runtime.json').read_text())
    assert man['seeds']==list(range(92400,92424))
    assert man['freeze_sha256']==digest_file(ROOT/'freeze.json')
    assert runtime['controlled_sha256']==digest_file(manifest)
    for stem in ([args.stem] if args.stem else STEMS):
        run(stem,man,runtime)
