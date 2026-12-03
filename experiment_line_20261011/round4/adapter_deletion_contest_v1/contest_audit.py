"""Independent equations and physical branch checks over one actual contest Journal.

No numerical engine kernel or selector is called. Reference arithmetic is charged
within CONTEST01 but separate from its operation proxy. No learner is replayed.
"""
import math
import numpy as np
from journal_reader import need, equal
from numerical_audit import materialize, same, forward, check_update


def exact_state(a, b, label):
    need(set(a) == set(b), label + ' fields')
    for group in ('p', 'm', 'v', 'age'):
        need(set(a[group]) == set(b[group]), label + ' group fields')
        for key in ('w', 'b', 'v', 'c'):
            x, y = a[group][key], b[group][key]
            need(x.dtype == y.dtype and x.shape == y.shape and np.array_equal(x, y), label+'/'+group+'/'+key)
    for key in ('ids', 'born'):
        need(a[key].dtype == b[key].dtype and a[key].shape == b[key].shape and np.array_equal(a[key], b[key]), label+'/'+key)
    for key in ('step', 'next_id'):
        need(type(a[key]) == type(b[key]) and a[key] == b[key], label+'/'+key)


def close(a, b, label):
    need(math.isfinite(float(a)) and math.isfinite(float(b)) and
         math.isclose(float(a), float(b), rel_tol=1e-13, abs_tol=1e-14), label)


def audit(raw, parsed, fit, terminal, returned, data, plan):
    initial = materialize(raw, fit['initial_state'])
    rng = np.random.default_rng(np.random.SeedSequence([17, 1, 8]))
    same(initial['p']['w'], rng.normal(0, 1/np.sqrt(2), (2,8)), 'initial w')
    same(initial['p']['v'], rng.normal(0, 1/np.sqrt(8), (8,6)), 'initial v')
    for group in ('m','v','age'):
        for x in initial[group].values():need(not np.any(x), 'initial optimizer zero')
    for key in ('b','c'):need(not np.any(initial['p'][key]), 'initial bias zero')
    need(initial['step']==0 and initial['next_id']==8, 'initial metadata')
    need(np.array_equal(initial['ids'],np.arange(8,dtype=np.int64)) and not np.any(initial['born']), 'initial identities')
    streams = {s['epoch']: raw.array(s['indices']) for s in fit['streams']}
    need(sorted(streams)==list(range(120)), '120 distinct shared epoch streams')
    update_rows=[]; parameters=0; decisions=[]; deletions=[]; clones=[]; selections=[]; gate_rows=[]
    current_end=None; chosen_index=None; before_edit=None; pending_gates=[]
    main_epochs=[]; paired_epochs={40:[],80:[],120:[]}
    for pos,row in enumerate(parsed['calls']):
        req=row['core']['request'];cat=req.get('category','');before=row['before'];after=row['output']['state'];value=row['output']['value']
        if cat=='opportunity_decision':
            current_end=req['end_epoch'];h=len(raw.array(before['current']['ids']))
            growth=current_end in (20,60,100)
            expected=dict(kind='grow' if growth else 'delete', amount=4 if growth else 1,
                          hp=h+4 if growth else h-1, legal=not growth)
            equal(value,expected);equal(before,after)
            decisions.append(dict(end=current_end,**expected));pending_gates=[]
        elif cat.startswith('train_'):
            branch=cat[len('train_'):];ep=req['epoch']
            if branch in ('ordinary','ordinary_after_refusal'):
                old,new=before['current'],after['current'];equal(before['alternatives'],after['alternatives'])
                main_epochs.append(ep)
            else:
                need(branch in ('continue','delete') and current_end in paired_epochs, 'known paired branch')
                slot=1 if branch=='continue' else 0
                need(len(before['alternatives'])==len(after['alternatives'])==2, 'both physical branches retained')
                old,new=before['alternatives'][slot],after['alternatives'][slot]
                equal(before['current'],after['current']);equal(before['alternatives'][1-slot],after['alternatives'][1-slot])
                paired_epochs[current_end].append((branch,ep))
            equal(before['best'],after['best'])
            need(old['step']==ep and new['step']==ep+1, 'actual absolute branch step')
            need(req['width']==len(raw.array(old['ids'])), 'actual branch width')
            check_update(raw,old,new,data,streams[ep])
            count=sum(raw.array(x).size for x in old['p'].values())
            need(count==9*req['width']+6, 'actual parameter geometry')
            parameters+=count;update_rows.append(dict(epoch=ep,branch=branch,width=req['width'],parameters=count))
        elif cat=='all_row_deletion_norms':
            need(current_end in (40,80,120), 'norm only admitted deletion')
            before_edit=before['current'];state=materialize(raw,before_edit)
            observed=raw.array(value);expected=np.sum(state['p']['v']*state['p']['v'],axis=1)
            same(observed,expected,'physical outgoing squared row norms')
            eligible=[i for i,born in enumerate(state['born']) if current_end//5-int(born)>=2]
            need(bool(eligible), 'deletion probation eligibility')
            chosen_index=min(eligible,key=lambda i:(float(observed[i]),int(state['ids'][i])))
            equal(before,after)
        elif cat=='deletion_copy':
            need(before_edit is not None and chosen_index is not None, 'norm precedes physical deletion')
            equal(before['current'],before_edit)
            source=materialize(raw,before_edit);deleted=materialize(raw,value)
            keep=[i for i in range(len(source['ids'])) if i!=chosen_index]
            expected={k:({q:np.take(x,keep,axis=1 if q=='w' else 0) if q!='c' else x.copy()
                         for q,x in v.items()} if k in ('p','m','v','age') else
                        np.take(v,keep) if k in ('ids','born') else v) for k,v in source.items()}
            exact_state(deleted,expected,'full physical deletion')
            equal(after,dict(current=before['current'],best=before['best'],alternatives=before['alternatives']+[value]))
            deletions.append(dict(end=current_end,deleted_stable_id=int(source['ids'][chosen_index]),physical_index=chosen_index,
                                  before_width=len(source['ids']),after_width=len(deleted['ids']),step=source['step']))
        elif cat=='continuation_copy':
            exact_state(materialize(raw,value),materialize(raw,before['current']),'full continuation clone')
            equal(after,dict(current=before['current'],best=before['best'],alternatives=before['alternatives']+[value]))
            need(len(after['alternatives'])==2, 'challenger then continuation copy order')
            clones.append(current_end)
        elif cat=='candidate_final_gate':
            index=len(pending_gates);need(index<2, 'exactly two paired gates')
            state_ref=before['alternatives'][1-index];state=materialize(raw,state_ref)
            _,_,losses,_=forward(state,data.gate_x,data.gate_y)
            same(losses,raw.array(value['losses']),'independent paired gate losses')
            observed=float(raw.array(value['losses']).mean());need(observed==value['ce'], 'paired gate raw mean')
            need(req['width']==len(state['ids']) and state['step']==current_end, 'paired final epoch/width')
            equal(before,after)
            pending_gates.append(dict(kind='continue' if index==0 else 'delete',state=state_ref,width=len(state['ids']),
                                      order=index,losses=value['losses'],ce=observed))
            gate_rows.append(dict(end=current_end,branch=pending_gates[-1]['kind'],ce=observed))
        elif cat=='paired_selection':
            need(len(pending_gates)==2, 'gates precede paired selection')
            continuation,challenger=pending_gates
            gain=raw.array(continuation['losses'])-raw.array(challenger['losses'])
            mean=float(np.sum(gain)/len(gain))
            se=float(np.sqrt(np.sum((gain-mean)**2)/(len(gain)-1))/np.sqrt(len(gain)))
            eligible=-mean<=.002
            continuation.update(mean_gain=0.,empirical_se=0.,eligible=True,score=continuation['ce']+.001*continuation['width'])
            challenger.update(mean_gain=mean,empirical_se=se,eligible=bool(eligible),score=challenger['ce']+.001*challenger['width'])
            winner=min([continuation]+([challenger] if eligible else []),key=lambda r:(r['score'],r['width'],r['order']))
            need(set(value)==set(winner), 'full paired result fields')
            for key in ('mean_gain','empirical_se','score'):close(value[key],winner[key],'paired '+key)
            for key in set(winner)-{'mean_gain','empirical_se','score'}:equal(value[key],winner[key])
            equal(before,after)  # engine mutates context only after this durable call closes
            next_before=parsed['calls'][pos+1]['before']
            equal(next_before,dict(current=value['state'],best=after['best'],alternatives=[]))
            selections.append(dict(end=current_end,selected_kind=winner['kind'],selected_order=winner['order'],
                continuation_ce=continuation['ce'],challenger_ce=challenger['ce'],paired_mean_gain=mean,
                empirical_se=se,eligible=bool(eligible),continuation_score=continuation['score'],
                challenger_score=challenger['score'],exact_score_tie=continuation['score']==challenger['score'],
                after_width=winner['width'],alternatives_cleared=True))
    need(len(update_rows)==126 and len(deletions)==len(clones)==len(selections)==3 and len(gate_rows)==6,'actual branch operation counts')
    need([x['end'] for x in decisions]==[20,40,60,80,100,120], 'six opportunity order')
    excluded={38,39,78,79,118,119}
    need(main_epochs==[e for e in range(120) if e not in excluded], 'ordinary/refused main epochs')
    for end,actual in paired_epochs.items():
        need(actual==[('continue',end-2),('continue',end-1),('delete',end-2),('delete',end-1)],'paired branch epoch order')
    need([x['epoch'] for x in fit['checkpoints']]==list(range(0,121,5)), '25 actual checkpoint epochs')
    gate=[]
    for cp,rec in zip(fit['checkpoints'],terminal['history']):
        state=materialize(raw,cp['state']);need(state['step']==cp['epoch'],'checkpoint step')
        _,_,losses,correct=forward(state,data.gate_x,data.gate_y)
        same(losses,raw.array(cp['gate_losses']),'checkpoint gate losses')
        need(np.array_equal(correct,raw.array(cp['gate_correct'])),'checkpoint correctness')
        observed=float(raw.array(cp['gate_losses']).mean());need(observed==rec['ce'] and float(raw.array(cp['gate_correct']).mean())==rec['accuracy'],'checkpoint reductions')
        gate.append(observed)
    best=min(range(25),key=lambda i:gate[i]);epoch=fit['checkpoints'][best]['epoch']
    equal(fit['selected_state'],fit['checkpoints'][best]['state'])
    need(epoch==fit['selected_epoch']==terminal['selected_epoch']==returned.selected_epoch,'earliest observed gate minimum')
    selected=materialize(raw,fit['selected_state']);exact_state(returned.selected_state,selected,'returned full selected state')
    need(returned.terminal_step==fit['terminal_state']['step']==120,'main terminal step120')
    need(returned.history==terminal['history'] and returned.events==terminal['events'],'returned full history/events')
    _,_,losses,correct=forward(selected,data.dev_x,data.dev_y)
    same(losses,raw.array(fit['development']['losses']),'development raw losses')
    need(np.array_equal(correct,raw.array(fit['development']['correct'])),'development correctness')
    same(returned.development['losses'],raw.array(fit['development']['losses']),'returned development losses')
    need(np.array_equal(returned.development['correct'],raw.array(fit['development']['correct'])),'returned development correct')
    need(returned.development['ce']==float(raw.array(fit['development']['losses']).mean()) and returned.development['accuracy']==float(raw.array(fit['development']['correct']).mean()),'development reductions')
    actions=[x['selected_kind'] for x in selections]
    path=next(x for x in plan['width_paths'] if x['actions']==actions)
    selected_width=len(selected['ids']);option=next(x for x in path['selected_width_variants'] if x['selected_width']==selected_width)
    need(parameters==path['parameter_updates'] and returned.work==parsed['total']==option['proxy'],'actual path parameter/proxy accounting')
    need([e['action'] for e in terminal['events'] if e['admitted']]==actions,'actual adopted edits vs evaluated proposals')
    need(sum(e['admitted'] for e in terminal['events'])==3 and all(e['extra_cap']==439959 for e in terminal['events']),'three default-budget admissions')
    return dict(independent_gradient_adam_checks=126,parameter_updates=parameters,independent_forward_checks=32,
        actual_main_epochs=120,unique_epoch_streams=120,physical_deletions=deletions,continuation_clones=clones,
        paired_selections=selections,selected_deletion_edits=actions.count('delete'),width_path=actions,
        selected_width=selected_width,terminal_width=len(raw.array(fit['terminal_state']['ids'])),selected_epoch=epoch,
        terminal_step=120,exact_full_state_restoration=True,minimum_tie_count=sum(x==gate[best] for x in gate),
        actual_minimum_tie_covered=sum(x==gate[best] for x in gate)>1,geometry_refusals=3,
        admitted_deletion_contests=3,proxy=returned.work,tolerance=dict(rtol=1e-13,atol=1e-14),
        audit_arithmetic_separately_charged=True,update_width_sequence=[x['width'] for x in update_rows])
