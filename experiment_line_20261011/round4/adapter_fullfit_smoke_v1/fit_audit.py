"""Independent full-fit equations over the one actual Journal's raw witnesses.

Reuses E10's distinct gradient/Adam equations, never numerics.train/forward.
Audit arithmetic is separately charged, outside the Journal operation proxy.
"""
import numpy as np
from journal_reader import need, equal
from numerical_audit import materialize, same, forward, check_update

def exact_state(actual, expected, label):
    need(set(actual)==set(expected), label+' fields')
    for group in ('p','m','v','age'):
        for key in ('w','b','v','c'):
            a,b=actual[group][key],expected[group][key]
            need(a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a,b),label+'/'+group+'/'+key)
    for key in ('ids','born'):
        need(np.array_equal(actual[key],expected[key]),label+'/'+key)
    for key in ('step','next_id'):need(actual[key]==expected[key],label+'/'+key)

def audit(raw, parsed, fit, terminal, returned, data):
    initial=materialize(raw,fit['initial_state'])
    rng=np.random.default_rng(np.random.SeedSequence([17,1,8]))
    same(initial['p']['w'],rng.normal(0,1/np.sqrt(2),(2,8)),'initial w')
    same(initial['p']['v'],rng.normal(0,1/np.sqrt(8),(8,6)),'initial v')
    for group in ('m','v','age'):
        for value in initial[group].values():need(not np.any(value),'initial optimizer zero')
    for key in ('b','c'):need(not np.any(initial['p'][key]),'initial bias zero')
    need(initial['step']==0 and initial['next_id']==8,'initial metadata')
    need(np.array_equal(initial['ids'],np.arange(8,dtype=np.int64)) and
         np.array_equal(initial['born'],np.zeros(8,dtype=np.int64)),'initial identity')
    streams={x['epoch']:raw.array(x['indices']) for x in fit['streams']}
    need(sorted(streams)==list(range(120)),'all actual stream epochs')
    updates=0;parameters=0;previous=fit['initial_state'];decisions=[]
    for row in parsed['calls']:
        request=row['core']['request'];category=request.get('category','')
        if category.startswith('train_'):
            epoch=request['epoch']
            need(epoch==updates,'strict actual epoch order')
            before=row['before']['current'];after=row['output']['state']['current']
            equal(before,previous)
            need(before['step']==epoch and after['step']==epoch+1,'actual one-batch step')
            check_update(raw,before,after,data,streams[epoch])
            need(sum(raw.array(x).size for x in before['p'].values())==78,'parameter count')
            previous=after;updates+=1;parameters+=78
        elif category=='opportunity_decision':
            decisions.append((request['end_epoch'],row['output']['value']))
    need(updates==120 and parameters==9360,'all actual parameter updates audited')
    equal(previous,fit['terminal_state'])
    expected=[(e,dict(kind='grow',amount=4,hp=12,legal=False) if e in (20,60,100)
               else dict(kind='delete',amount=1,hp=7,legal=True)) for e in (20,40,60,80,100,120)]
    equal(decisions,expected)
    need(len(terminal['events'])==6 and all(x['admitted'] is False and x['action']=='continue'
          and x['width_before']==x['width_after']==8 and x['extra_cap']==0 for x in terminal['events']),
          'six actual no-edit refusals')
    metrics=0;gate=[]
    need([x['epoch'] for x in fit['checkpoints']]==list(range(0,121,5)),'25 checkpoint epochs')
    for cp,record in zip(fit['checkpoints'],terminal['history']):
        state=materialize(raw,cp['state'])
        need(state['step']==cp['epoch'],'checkpoint batch step')
        _,_,losses,correct=forward(state,data.gate_x,data.gate_y)
        same(losses,raw.array(cp['gate_losses']),'checkpoint gate losses')
        need(np.array_equal(correct,raw.array(cp['gate_correct'])),'checkpoint gate correctness')
        observed=float(raw.array(cp['gate_losses']).mean())
        need(observed==record['ce'] and float(raw.array(cp['gate_correct']).mean())==record['accuracy'],
             'checkpoint reductions')
        gate.append(observed);metrics+=1
    chosen=min(range(len(gate)),key=lambda i:gate[i])
    epoch=fit['checkpoints'][chosen]['epoch'];minimum=gate[chosen]
    equal(fit['selected_state'],fit['checkpoints'][chosen]['state'])
    need(epoch==fit['selected_epoch']==terminal['selected_epoch']==returned.selected_epoch,
         'earliest strict gate minimum restoration')
    selected=materialize(raw,fit['selected_state'])
    exact_state(returned.selected_state,selected,'returned full selected state')
    need(returned.terminal_step==fit['terminal_state']['step']==120,'terminal step120 retained')
    need(returned.history==terminal['history'] and returned.events==terminal['events'],
         'returned history/events')
    _,_,losses,correct=forward(selected,data.dev_x,data.dev_y)
    same(losses,raw.array(fit['development']['losses']),'development losses')
    need(np.array_equal(correct,raw.array(fit['development']['correct'])),'development correct')
    same(returned.development['losses'],raw.array(fit['development']['losses']),'returned development losses')
    need(np.array_equal(returned.development['correct'],raw.array(fit['development']['correct'])),
         'returned development correct')
    need(returned.development['ce']==float(raw.array(fit['development']['losses']).mean()) and
         returned.development['accuracy']==float(raw.array(fit['development']['correct']).mean()),
         'returned development reductions')
    metrics+=1;need(metrics==26,'25gate plus1development independent forwards')
    return dict(independent_gradient_adam_checks=updates,parameter_updates=parameters,
                independent_forward_checks=metrics,selected_epoch=epoch,terminal_step=120,
                exact_full_state_restoration=True,minimum_tie_count=sum(x==minimum for x in gate),
                actual_minimum_tie_covered=sum(x==minimum for x in gate)>1,
                source_rule='strict ce<best_ce retains earliest equal minimum',
                geometry_refusals=3,zero_extra_cap_deletion_refusals=3,
                tolerance=dict(rtol=1e-13,atol=1e-14),audit_arithmetic_separately_charged=True)
