"""Independent probability-domain refit of every synthetic gate path and selected branch."""
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[3];OUT=HERE/"results"
PREVIOUS=HERE.parents[1]/"round_14/prototype/check_ledgers.py"
spec=importlib.util.spec_from_file_location("independent_edit_replay",PREVIOUS)
r14=importlib.util.module_from_spec(spec);spec.loader.exec_module(r14)
pr=r14.pr
near,same,digest=pr.near,pr.same,pr.digest
MODES=("base","warm_anchor","warm_two","immediate","mixture","mutable_one","protected_two","joint","strict_joint","separate_no_fallback","separate")
GATED=MODES[5:]; EDIT=("immediate",*GATED)
SEEDS=tuple(range(91500,91524));DELAYS=r14.DELAYS;LAWS=r14.LAWS
J,N,B,WARM,MID,FINAL=r14.J,r14.N,r14.B,r14.WARM,r14.MID,r14.FINAL
PER=r14.PER; CAT=r14.CAT
L10,L20=math.log(10),math.log(20)


def judge(mode,kind,n,losses):
    ls,lk,lt=losses;st,sk,kt=ls-lt,ls-lk,lk-lt
    separate=mode in ("separate","separate_no_fallback")
    test_kt=separate and kind=="replace";test_sk=mode=="separate" and kind=="replace"
    threshold=L20 if kind=="replace" and (separate or mode=="strict_joint") else L10
    if n==0:b,c="S","no_valid"
    elif st>=threshold and (not test_kt or kt>=L10):
        b,c="T","direct" if kind!="replace" else "incremental" if test_kt else "joint"
    elif test_sk and sk>=L20:b,c="K","fallback"
    else:b,c="S","retain"
    return b,c,threshold,L10 if test_kt else None,L20 if test_sk else None


def replay(cost,y,theta,mode,delay,commission):
    a,b=commission[:2];state=() if not a or mode=="base" else (a,)
    if mode=="warm_two":state=tuple(sorted(i for i in (a,b) if i))
    pending=None
    p=cost.q.copy();shadow=np.full_like(p,np.nan);cut=shadow.copy()
    states=[() for _ in range(B)];challenge=[None]*B;cuts=[None]*B
    clocks=np.full(B,-1);sizes=np.zeros(B,dtype=int);ranks=[];reviews=[];edits=[]
    for t in range(WARM,B+delay):
        old=t-delay
        if old==pending:
            S=states[old];T=challenge[old];K=cuts[old];q3=np.array([p[old],cut[old],shadow[old]])
            assert K==tuple(sorted(set(S)&set(T)))
            loss=-np.log(np.where(y[old],q3,1-q3)).sum(axis=1)
            risk=-(theta[old]*np.log(q3)+(1-theta[old])*np.log1p(-q3)).sum(axis=1)
            kind="insert" if S==K else "delete" if T==K else "replace"
            branch,cause,threshold,incremental,fallback=judge(mode,kind,N,loss)
            decision={"S":S,"K":K,"T":T}[branch];qual=branch!="S";tail=t>=B
            installed=qual and not tail;result=decision if installed else S
            if installed:edits.append((t,S,result))
            state=result
            reviews.append(dict(block=old,S=S,K=K,T=T,kind=kind,branch=branch,cause=cause,decision=decision,result=result,
                    threshold=threshold,incremental=incremental,fallback=fallback,qualified=qual,installed=installed,
                    effective=t if installed else None,tail=tail,loss=loss,risk=risk))
            pending=None
        if t>=B:continue
        if mode in EDIT and pending is None:
            best,oldraw,newraw,oldd,newd,count=cost.rank(state,mode,a,t,delay);wins=newd<oldd
            size=int(count);sizes[t]=size
            ranks.append(dict(t=t,history=list(range(t-delay-3,t-delay+1)),inc=state,best=best,strict=wins,count=size,
                incumbent_loss=oldraw,winner_loss=newraw,incumbent_rounded_loss=oldd,winner_rounded_loss=newd))
            if wins:
                if mode=="immediate":edits.append((t,state,best));state=best
                else:
                    pending=t;challenge[t]=best;cuts[t]=tuple(sorted(set(state)&set(best)))
                    shadow[t]=cost.probability(t,best);cut[t]=cost.probability(t,cuts[t])
        p[t]=cost.probability(t,state);states[t]=state
        if pending is not None:clocks[t]=pending
    return dict(p=p,shadow=shadow,cut=cut,states=states,nom=challenge,cuts=cuts,pending=clocks,
                sizes=sizes,ranks=ranks,reviews=reviews,edits=edits)


def ranks_and_edits(tr,arm,truth,cost,err):
    r14.audit_edits(tr['edits'],arm['edits'],tr['states'],truth,cost)
    for own,native in zip(tr['ranks'],arm['rankings'],strict=True):
        same(native,dict(block_id=own['t'],history_block_ids=own['history'],history_valid_rows=4*N,
             incumbent_state=list(own['inc']),winner_state=list(own['best']),strict=own['strict'],neighborhood_size=own['count']))
        for k in ('incumbent','winner'):
            for suffix in ('loss','rounded_loss'):
                field=k+'_'+suffix
                near(native[field],own[field],'historical_'+suffix,err,1.1e-10 if suffix=='rounded_loss' else 2e-12)


def padded_or_absent(s):
    return (-1,-1) if s is None else r14.padded(s)


def evidence(mode,gate,arm,tr,delay,arr,err):
    ci,si=DELAYS.index(delay),GATED.index(mode);counts=Counter()
    for key,own in (('nominee_ids',tr['nom']),('cut_ids',tr['cuts'])):
        assert np.array_equal(arr[key][ci,si],[padded_or_absent(s) for s in own]),key
    assert np.array_equal(arr['pending_review_blocks'][ci,si],tr['pending'])
    near(arr['shadow_probabilities'][ci,si],tr['shadow'],'original_T_probability',err,5e-14)
    near(arr['cut_probabilities'][ci,si],tr['cut'],'original_K_probability',err,5e-14)
    ranked={v['block_id']:v for v in arm['rankings']}
    edits={v['origin']:v for v in arm['edits']}
    same(gate,dict(edits=arm['edits'],no_install=not bool(edits),terminal_qualified=sum(v['tail'] and v['qualified'] for v in tr['reviews'])))
    for f,g,d in zip(tr['reviews'],gate['reviews'],gate['decisions'],strict=True):
        S,K,T=f['S'],f['K'],f['T'];t=f['block'];br=f['branch']
        same(d,dict(block_id=t,incumbent_state=list(S),challenger_state=list(T),cut_state=list(K),ranking=ranked[t]))
        action=None if not f['installed'] else "delete" if br=="K" else f['kind']
        same(g,dict(block_id=t,incumbent_state=list(S),challenger_state=list(T),cut_state=list(K),
                valid_count=N,terminal=f['tail'],qualified=f['qualified'],installed=f['installed'],
                decision_branch=br,cause=f['cause'],result_state=list(f['result']),decision_state=list(f['decision']),
                installed_state=list(f['result']) if f['installed'] else None,effective_issue_id=f['effective'],
                proposed_action=f['kind'],action=action,release_before_issue=None if f['tail'] else t+delay))
        for key,k in (('threshold','threshold'),('incremental_threshold','incremental'),('fallback_threshold','fallback')):
            if f[k] is None:assert g[key] is None
            else:near(g[key],f[k],key,err,1e-14)
        ls,lk,lt=f['loss']
        for key,val in (('incumbent_loss',ls),('cut_loss',lk),('challenger_loss',lt),('gain',ls-lt),
                        ('gain_st',ls-lt),('gain_sk',ls-lk),('gain_kt',lk-lt)):
            near(g[key],val,key,err,1e-12)
        ea,eb,ec=f['risk']
        for k,v in (('expected_gain_st',ea-ec),('expected_gain_sk',ea-eb),('expected_gain_kt',eb-ec)):
            near(g[k],v,k,err,1e-12)
        same(g,dict(removal_pass20=ls-lk>=L20,incremental_pass10=lk-lt>=L10,joint_pass20=ls-lt>=L20,joint_pass10=ls-lt>=L10,
            cut_use='alias' if f['kind']!='replace' else 'decision' if mode.startswith('separate') else 'audit'))
        near(g['gain_st'],g['gain_sk']+g['gain_kt'],'gain_decomposition',err,1e-12)
        if f['installed']:
            edit=edits[t]
            same(edit,dict(reason=f['cause'],before=list(S),after=list(f['result']),proposed=list(T),cut_state=list(K),
                 action=action,decision_branch=br,effective_issue_id=f['effective']))
            near(edit['gain'],ls-lk if br=='K' else ls-lt,'gain_of_actual_installed_state',err,1e-12)
        else:assert t not in edits
        counts.update({'fresh_reviews':1,'branch_'+br:1,'terminal_reviews':int(f['tail']),
             'qualified_terminal_'+br:int(f['tail'] and f['qualified']),'installed_'+br:int(f['installed'])})
        if f['kind']=="replace":
            counts['replacement_proposals']+=1
            gone,=set(S)-set(K);added,=set(T)-set(K)
            assert g['same_pair']==(CAT[gone][:2]==CAT[added][:2])
    summarize_replacements(gate['replacement_gains'],tr['reviews'],err)
    return counts


def verify(raw,law,row,arr,err):
    coords,x,z,mask,h,q,u,_=raw
    y,theta,truth,U,V=r14.law_data(raw,law); cost=r14.Losses(raw,y)
    targets=[tuple(sorted(int(i) for i in s if i)) for s in truth]
    p=arr['probabilities']; assert p.shape==(2,len(MODES),B,N) and np.all((p>0)&(p<1)) and arr['valid'].all()
    for key,g in (('labels',y),('bases',q),('feature_masks',mask),('true_entry_ids',truth)):
        assert np.array_equal(arr[key],g),key
    near(arr['true_probabilities'],theta,'true_probability',err,6e-15)
    same(row,dict(law=law,U=U,V=V,middle_truth=list(targets[MID]),final_truth=list(targets[FINAL]),
                  coordinates=dict(zip(('anchor','A','B','C','D'),coords))))
    rawbytes=np.column_stack((q.astype('>f8').view(np.uint8).reshape(-1,8),x.reshape(-1,J),y.ravel())).astype(np.uint8)
    for k,bb in (('input_sha256',rawbytes.tobytes()),('through_pre_sha256',rawbytes[:MID*N].tobytes()),
                 ('through_middle_sha256',rawbytes[:FINAL*N].tobytes()),('warm_sha256',rawbytes[:WARM*N].tobytes()),
                 ('features_base_sha256',x.tobytes()+q.astype('>f8').tobytes())):
        assert row[k]==hashlib.sha256(bb).hexdigest()
    entropy=-(theta*np.log(theta)+(1-theta)*np.log1p(-theta))
    losses=np.zeros((len(DELAYS),len(MODES),len(PER),2));counts=Counter()
    for per,span in PER.items():
        if per!='warm':near(row['bayes_entropy'][per],entropy[span].sum(),'entropy',err)
    for ci,delay in enumerate(DELAYS):
        group=row['clocks'][str(delay)];commission=cost.commissioning(delay);A=commission[0]
        same(group,dict(anchor_id=A))
        native={m:replay(cost,y,theta,m,delay,commission) for m in MODES if m!='mixture'}
        branches=('protected_two','mutable_one')
        bstates={m:native[m]['states'] for m in branches}
        mx,=np.flatnonzero(np.asarray(MODES)=='mixture')
        native['mixture']=dict(p=.5*(native[branches[0]]['p']+native[branches[1]]['p']),states=None,
            sizes=native[branches[0]]['sizes']+native[branches[1]]['sizes'])
        for j,m in enumerate(branches):
            k=MODES.index(m)
            assert np.array_equal(p[ci,k],arr['mixture_components'][ci,j])
            assert np.array_equal(arr['active_ids'][ci,k],arr['mixture_component_states'][ci,j])
        assert np.array_equal(p[ci,mx],np.mean(arr['mixture_components'][ci],axis=0))
        for k,m in enumerate(MODES):
            tr=native[m];arm=group['policies'][m];served=p[ci,k];ss=tr['states']
            near(served,tr['p'],'served_'+m,err,6e-14)
            assert arm['forecast_sha256']==hashlib.sha256(served.astype('>f8').tobytes()).hexdigest()
            assert np.array_equal(arr['neighbor_counts'][ci,k],tr['sizes'])
            anchor_col=np.full(B,-1)
            if m!='base':anchor_col[WARM:]=A
            assert np.array_equal(arr['anchor_ids'][ci,k],anchor_col),(m,'anchor_ids')
            r14.audit_commission(m,arm,commission,delay,err)
            work_tables(arm,m,tr,delay,A,group['policies'])
            expected_calendar=[[t,t+delay if t+delay<B else None,int(t+delay>=B),N] for t in range(B)]
            same(arm,dict(releases=expected_calendar,terminal_originals=list(range(B-delay,B))))
            if m=='mixture':
                active=np.zeros((B,2),int);active[WARM:]=-1
                coefs=np.zeros((B,2));coefs[WARM:]=np.nan
                full=[all(bstates[m0][t]==target for m0 in branches) for t,target in enumerate(targets)]
                for branch in branches:
                    bb=group['policies'][branch]
                    same(arm['component_receipt_hashes'][branch],dict(rank_sha256=bb['ranking_sha256'],review_sha256=bb['review_sha256']))
            else:
                active=[r14.padded(s) for s in ss]
                coefs=[[sum(CAT[e][2] for e in s if CAT[e][:2]==CAT[v][:2]) for v in (U,V)] for s in ss]
                full=[s==target for s,target in zip(ss,targets,strict=True)]
                ranks_and_edits(tr,arm,truth,cost,err)
                counts['ranked_issues']+=len(tr['ranks']);counts['ranked_candidate_states']+=sum(int(x['count']) for x in tr['ranks'])
                if m in GATED:counts.update(evidence(m,group['search'][m],arm,tr,delay,arr,err))
            assert np.array_equal(arr['active_ids'][ci,k],active)
            near(arr['pair_coefficients'][ci,k],coefs,'signed_coefficients',err,0.)
            assert np.array_equal(arr['function_match'][ci,k],full)
            r14.structure(m,arm['discovery'],ss,full,truth,U,V,A,bstates)
            mechanism(m,arm['mechanism'],ss,full,truth)
            observed=-np.log(np.where(y,served,1-served))
            er=-(theta*np.log(served)+(1-theta)*np.log1p(-served))
            near(arr['expected_losses'][ci,k],er,'casewise_expected_loss',err,9e-15)
            for j,(per,span) in enumerate(PER.items()):
                n=y[span].size;L,R=math.fsum(observed[span].ravel()),math.fsum(er[span].ravel())
                losses[ci,k,j]=[L,R]
                for metric,value in (('loss',L),('per_case',L/n),('risk',R),('risk_per_case',R/n),('excess_risk',R-entropy[span].sum())):
                    near(arm[metric][per],value,'absolute_'+metric,err,3e-8)
                for th in r14.prev.THRESHOLDS:
                    assert arm['alarms'][per][f'{th:.2f}']==r14.prev.actions(served[span].ravel(),y[span].ravel(),th)
        assert len(group['contrasts'])==len(MODES)*(len(MODES)-1)//2
        for name,record in group['contrasts'].items():
            a,b=map(MODES.index,name.split('_minus_'))
            frac=lambda k:float(np.mean(arr['function_match'][ci,k,FINAL:]))
            near(record['final_exact_fraction_delta'],frac(a)-frac(b),'final_exact_fraction_delta',err,1e-14)
            r14.compare(record,p[ci,a],p[ci,b],y,losses[ci,a]-losses[ci,b],err)
    diff=losses[0]-losses[1]
    for k,m in enumerate(MODES):
        r14.compare(row['delay_two_minus_one'][m],p[0,k],p[1,k],y,diff[k],err)
    interaction=diff[MODES.index('separate')]-diff[MODES.index('joint')]
    for pi,per in enumerate(PER):
        if per=='warm':continue
        for j,metric in enumerate(('loss','risk')):
            near(row['delay_by_primary_policy'][metric][per],interaction[pi,j],'interaction',err,3e-8)
    return losses,counts



def aggregate(group,loss,err):
    sr=group['summary']; rows=group['seeds']
    def intervals(rec,x):
        for i,(phase,span) in enumerate(PER.items()):
            if phase=='warm':continue
            for j,metric in enumerate(('loss','risk')):
                r14.pr.summary(rec[phase][metric],x[:,i,j],err)
                r14.pr.summary(rec[phase][('per_case','risk_per_case')[j]],x[:,i,j]/((span.indices(B)[1]-span.indices(B)[0])*N),err)
    for ci,delay in enumerate(DELAYS):
        c=sr['clocks'][str(delay)];hh=[r['clocks'][str(delay)] for r in rows]
        for k,m in enumerate(MODES):
            ar=c['policies'][m];aa=[r['policies'][m] for r in hh]
            pool_mechanism(ar['mechanism'],aa,err)
            for i,phase in enumerate(PER):
                for j,metric in enumerate(('loss','risk')):
                    r14.pr.summary(ar[metric][phase],loss[:,ci,k,i,j],err)
                for t in r14.prev.THRESHOLDS:
                    th=f'{t:.2f}'
                    assert Counter(ar['alarms'][phase][th])==sum((Counter(z['alarms'][phase][th]) for z in aa),Counter())
            if m not in ('base','mixture'):assert ar['matching_warm_anchor']==sum(z['anchor_id']==r['U'] for z,r in zip(aa,rows,strict=True))
            for phase,p in ar['phases'].items():
                ds=[a['discovery']['phases'][phase] for a in aa]
                r14.aggregation_hits(p['full_function'],[d['full_function'] for d in ds])
                if m!='mixture':
                    for key in ('at_least_one','full_ids'):r14.aggregation_hits(p[key],[d[key] for d in ds])
                    assert p['whole_function_feasible']==sum(d['whole_function_feasible'] for d in ds)
                    for role in ('U','V'):
                        for state in ('present','absent'):r14.aggregation_hits(p['terms'][role][state],[d['terms'][role][state] for d in ds])
                else:
                    for b,v in p['components'].items():r14.aggregation_hits(v,[d['constituent_full_function'][b] for d in ds])
            ds=[a['discovery']['sequential'] for a in aa]
            for key,z in ar['sequential'].items():
                native='first_direct_retirement_global' if key=='direct_retirement' else key
                if isinstance(z,dict):r14.censored(z,[r[native] for r in ds])
                else:assert z==sum(r[native] for r in ds)
            if m in EDIT:
                audits=c['search'][m];ev=[e for a in aa for e in a['edits']];rs=[e for a in aa for e in a['rankings']]
                same(audits,dict(edits=len(ev),no_edits=sum(not a['edits'] for a in aa),rank_scans=len(rs),
                                 sum_neighbor_states=sum(r['neighborhood_size'] for r in rs),sum_reread_history_valid=sum(r['history_valid_rows'] for r in rs),
                                 actions=dict(Counter(e['edit_kind'] for e in ev)),refills=sum(e['refill'] for e in ev),
                                 same_pair_revision=sum(e['same_pair_revision'] for e in ev),same_pair_sign_reversal=sum(e['same_pair_sign_reversal'] for e in ev)))
                if m in GATED:
                    events=[e for r in hh for e in r['search'][m]['reviews']]
                    summarize_replacements(audits['replacement_gains'],events,err)
                    same(audits,dict(openings=len(events),terminal_reviews=sum(e['terminal'] for e in events),
                              terminal_qualified=sum(e['qualified'] and e['terminal'] for e in events),
                              **{kk:sum(e[kk] for e in events) for kk in ('same_cube_function','numerically_equal_test_forecasts','numerically_tied_gain')}))
        for name,rec in c['contrasts'].items():
            fractions=np.array([r['contrasts'][name]['final_exact_fraction_delta'] for r in hh])
            fraction_summary(rec['final_exact_fraction_delta'],fractions,err)
            a,b=map(MODES.index,name.split('_minus_'));intervals(rec,loss[:,ci,a]-loss[:,ci,b])
    diff=loss[:,0]-loss[:,1]
    for k,m in enumerate(MODES):intervals(sr['delay_two_minus_one'][m],diff[:,k])
    for j,metric in enumerate(('loss','risk')):
        for i,phase in enumerate(PER):
            if phase!='warm':r14.pr.summary(sr['delay_by_primary_policy'][metric][phase],diff[:,MODES.index('separate'),i,j]-diff[:,MODES.index('joint'),i,j],err)


def fraction_summary(rec,fraction,err):
    vals=np.asarray(fraction,dtype=float)
    pr.summary({k:rec[k] for k in ('mean','approx_95')},vals,err)
    near(rec['seed_ordered'],vals,'fraction_seed_values',err,1e-14)
    same(rec,dict(more_equal_less_exact=[int((vals>1e-12).sum()),int((abs(vals)<=1e-12).sum()),int((vals< -1e-12).sum())]))


def mechanism(mode,rec,ss,whole,truth):
    same(rec,dict(discrete=mode!='mixture'))
    for phase,span in PER.items():
        if phase in ('all','warm'):continue
        total=len(whole[span])*N;exact=sum(whole[span])*N
        expected=dict(valid=total,exact_cases=exact,never_exact=not exact,fraction=exact/total)
        if mode!='mixture':
            names=('unrelated_pair','wrong_coefficient','any_false_signed_entry')
            found={k+s:0 for k in names for s in ('_cases','_term_cases')}
            hits=0
            for state,target in zip(ss[span],truth[span],strict=True):
                ids=set(target)-{0}; pairs={CAT[j][:2] for j in ids}
                false=set(state)-ids; unrelated=sum(CAT[i][:2] not in pairs for i in false)
                for k,num in zip(names,(unrelated,len(false)-unrelated,len(false)),strict=True):
                    found[k+'_cases']+=int(num>0)*N;found[k+'_term_cases']+=num*N
                hits+=int(any(CAT[i][:2] in pairs for i in state))*N
            expected.update(**found,physical_true_pair_present_cases=hits)
        same(rec['phases'][phase],expected)
    assert rec['final_exact_fraction']==sum(whole[FINAL:])/(B-FINAL)


def work_tables(arm,mode,tr,delay,A,branches):
    if mode in GATED:
        rows=tr['reviews'];adapt={**tr,'reviews':[{**r,'nom':r['T']} for r in rows]}
        r14.work_tables(arm,mode if mode in ('mutable_one','protected_two') else 'mutable_two',adapt,delay,A,branches)
        reps=[r for r in rows if r['kind']=='replace']; n=len(reps)
        ww=arm['work']['scored']
        same(ww,dict(cut_aliases=len(rows)-n,replacement_reviews=n,incremental_approvals=sum(r['cause']=='incremental' for r in rows),
              fallback_approvals=sum(r['branch']=='K' for r in rows),fallback_installs=sum(r['branch']=='K' and r['installed'] for r in rows)))
        for prefix in ('decision_cut_','audit_cut_'):
            enabled=(prefix=='decision_cut_')==(mode in ('separate','separate_no_fallback'))
            exp=dict(forecasts=n,rows=N*n,loss_rows=N*n,base_logit_rows=N*n,pending_bytes=8*N*n,
                     sigmoid_rows=N*sum(bool(r['K']) for r in reps),term_products=N*sum(len(r['K']) for r in reps))
            same(ww,{prefix+k:v*enabled for k,v in exp.items()})
    else:r14.work_tables(arm,mode,tr,delay,A,branches)


def projected(e):
    fields=('gain_st','gain_sk','gain_kt','expected_gain_st','expected_gain_sk','expected_gain_kt')
    if 'gain_st' in e:
        return dict(kind=e['proposed_action'],action=e['action'],branch=e['decision_branch'],cause=e['cause'],tail=e['terminal'],
                    installed=e['installed'],gains=[e[k] for k in fields])
    gains=[]
    for name in ('loss','risk'):
        a,b,c=e[name];gains.extend((a-c,a-b,b-c))
    return dict(kind=e['kind'],branch=e['branch'],cause=e['cause'],tail=e['tail'],installed=e['installed'],
                action=('delete' if e['branch']=='K' else e['kind']) if e['installed'] else None,gains=gains)


def summarize_replacements(report,events,err):
    trials=[projected(e) for e in events];reps=[r for r in trials if r['kind']=='replace']
    fields=('gain_st','gain_sk','gain_kt','expected_gain_st','expected_gain_sk','expected_gain_kt')
    def check(rec,records):
        same(rec,dict(reviews=len(records),valid=N*len(records)))
        for j,k in enumerate(fields):near(rec[k],math.fsum(r['gains'][j] for r in records),'stratified_'+k,err,2e-9)
        approx=max((abs(r['gains'][0]-r['gains'][1]-r['gains'][2]) for r in records),default=0.)
        near(rec['max_identity_error'],approx,'stratified_decomposition',err,2e-12)
    check(report,reps)
    for b,group in report['by_decision'].items():check(group,[r for r in reps if r['branch']==b])
    for b,group in report['by_cause'].items():check(group,[r for r in reps if r['cause']==b])
    removal=[r for r in reps if r['gains'][1]>=L20];check(report['given_removal_pass20'],removal)
    check(report['given_removal_below20'],[r for r in reps if r['gains'][1]<L20])
    same(report,dict(eligible_fallback=sum(r['branch']=='K' for r in reps),
        installed_fallback=sum(r['branch']=='K' and r['installed'] for r in reps),
        terminal_fallback=sum(r['branch']=='K' and r['tail'] for r in reps),
        joint20_incremental_below10=sum(r['gains'][0]>=L20 and r['gains'][2]<L10 for r in reps),
        removal20_incremental_below10=sum(r['gains'][2]<L10 for r in removal),
        direct_deletions=sum(r['kind']=='delete' and r['action']=='delete' for r in trials)))


def pool_mechanism(rec,arms,err):
    records=[a['mechanism'] for a in arms]
    pr.summary(rec['final_exact_fraction'],np.asarray([r['final_exact_fraction'] for r in records]),err)
    fail=[r['phases']['final'] for r in records if r['phases']['final']['never_exact']]
    same(rec,dict(seeds=len(arms),never_final=len(fail)))
    if records[0]['discrete']:
        same(rec,dict(never_recovered_final_unrelated_pair_cases=sum(r['unrelated_pair_cases'] for r in fail),
                 never_recovered_final_valid_cases=sum(r['valid'] for r in fail)))
    for phase,r in rec['phase_totals'].items():
        rows=[x['phases'][phase] for x in records]
        for key in rows[0]:
            if key=='fraction':near(r['mean_fraction'],np.mean([d[key] for d in rows]),'all_seed_fraction',err,1e-14)
            else:assert r[key]==sum(d[key] for d in rows)


def main():
    freeze='adfffb61ae5083543c9ca3a5e0fc50bc6bd7fd8ddc3897471e18bd4730c15528'
    assert digest(HERE/'freeze.json')==freeze
    for src,h in json.loads((HERE/'freeze.json').read_text())['sha256'].items():assert digest(ROOT/src)==h,src
    errors=Counter();totals=Counter();packed=r14.GroupFile(OUT/'controlled.json')
    try:
        data=packed.head
        same(data,dict(freeze_sha256=freeze,policies=list(MODES),search_policies=list(GATED),delays=list(DELAYS),laws=list(LAWS),
            seeds=list(SEEDS),entries=[list(x) if x else None for x in CAT],width=J,warm_blocks=WARM,scored_blocks=B-WARM,block_rows=N,
            primary='add_retire_old/delay 2/separate_minus_joint'))
        for law in LAWS:
            name=law+'.npz';assert digest(OUT/name)==data['ledgers'][name]
            group=packed.get(law);values=[]
            with np.load(OUT/name,allow_pickle=False) as ff:
                assert set(ff.files)=={f'seed_{s}_{k}' for s in SEEDS for k in data['fields']}
                for i,(s,record) in enumerate(zip(SEEDS,group['seeds'],strict=True)):
                    assert (record['seed'],record['law'])==(s,law)
                    arr={k:ff[f'seed_{s}_{k}'] for k in data['fields']}
                    L,counts=verify(pr.raw(s),law,record,arr,errors);values.append(L);totals.update(counts)
                    if (i+1)%6==0:print(law,i+1,'of',len(SEEDS),flush=True)
            aggregate(group,np.asarray(values),errors);del group
    finally:packed.close()
    streams=len(SEEDS)*len(LAWS);clocks=streams*len(DELAYS);paths=clocks*len(MODES)
    sources=[Path(__file__),PREVIOUS,r14.HELPER,pr.HELPER,r14.prev.HELPER]
    receipt=dict(status="PASS",freeze_sha256=freeze,controlled_sha256=digest(OUT/'controlled.json'),archive_sha256=data['ledgers'],
        sources={p.relative_to(ROOT).as_posix():digest(p) for p in sources},streams=streams,clock_streams=clocks,policy_paths=paths,
        issued_probabilities=paths*B*N,scored_probabilities=paths*(B-WARM)*N,casewise_expected_losses=paths*B*N,
        mixture_constituent_probabilities=clocks*2*B*N,reconstructed_policy_release_receipts=paths*B,
        newly_nominated_S_K_T_probability_triples=totals['fresh_reviews']*N,search_schedules=clocks*len(GATED),
        threshold_phase_tables=paths*len(PER)*len(r14.prev.THRESHOLDS),operations=totals,maximum_absolute_errors=errors)
    (HERE/'ledger_verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print('PASS',totals)


if __name__=='__main__':main()
