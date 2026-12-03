"""Proposed exact fake-byte integration entry point; NOT executed in E07.

This exercises actual durable formats, physical edit witnesses and the complete
Bridge.utility path for 12 selected units. Full 120-epoch Bridge.fit coverage
remains a distinct subsequent batch; this script never calls a model kernel.
"""
from pathlib import Path
import argparse
import copy
import json
import numpy as np
from fake_durable import Writer,Array,state,grow,delete,train,h,j,configure_budget,write_bytes,GENERATED
from frozen_costs import Costs
from journal_reader import parse_journal,Rejected,need,equal
from journal_bridge import Bridge
from prior_work import quarantine

SHAPE=dict(d=2,c=6,n=4,g=2,v=2)
ROWS={k:h(('fake-row-order/'+k).encode()) for k in ('fit','gate','development')}


def metrics(ce,correct=False):
    result=dict(losses=Array([ce,ce],'<f8',[2]),ce=ce)
    if correct:result.update(correct=Array([1,0],'|b1',[2]),accuracy=.5)
    return result


def make(root,mutation=None,utility=True):
    sources={str(Path(__file__).resolve()):h(Path(__file__).read_bytes())}
    fixture=dict(provenance='fake_durable_software_only',generator_seed=91,sha256=h(b'fake-not-data'),**SHAPE)
    w=Writer(root,sources,dict(seeds=[17],fixture=fixture,task='fake-durable-bridge-v1'))
    c=Costs(**SHAPE);a=state();b=grow(a);d=delete(b,0)
    value=dict(before=a,grown=b,deleted=d,checkpoints=[dict(epoch=0,state=a,metrics=metrics(.9,True)),dict(epoch=20,state=b,metrics=metrics(.7,True)),dict(epoch=40,state=d,metrics=metrics(.7,True))],growth_losses=[metrics(.9),metrics(.7)],deletion_losses=[metrics(.7),metrics(.699)],screened_midpoints=[dict(order=1,width=12,ce=.7),dict(order=2,width=7,ce=.701)],refusal_extra_cap=0,eligible_before=[0,1,2,3,4,5,6,7],eligible_at=list(range(12)))
    if mutation=='contradict_ce':value['checkpoints'][1]['metrics']['ce']=0.
    if mutation=='contradict_accuracy':value['checkpoints'][1]['metrics']['accuracy']=1.
    if mutation=='wrong_slice':value['deleted']['m']['w'].values[0]+=1
    if mutation=='next_id_reset':value['deleted']['next_id']=11
    if mutation=='legacy_missing':del value['checkpoints'][0]['metrics']['correct']
    if mutation=='null_container':value['checkpoints'][0]=None
    if mutation=='probation_boundary':value['eligible_before']=list(range(12))
    if mutation=='wrong_survivor':value['screened_midpoints'][1]['ce']=.9
    w.begin('fixture/fragments',{'purpose':'fake-only'});w.call('full',{'category':'fixture_fragments'},c.copy_state(8,12)+c.copy_state(12,11),{},value,{});w.end()
    if utility:
        selected=b;ids=selected['ids'].values;born=selected['born'].values;H=len(ids);ctx=dict(selected=selected,continuation=None,deleted=None,endpoints=[]);work=0
        w.begin('utility/candidate/17',dict(fit='fit/candidate/17',unit_ids=ids,full_reservation=c.utility(H)))
        def call(label,cost,value,before):
            nonlocal work
            req=dict(operation=label,seed=17)
            if label=='continuation_development' or label.endswith('/immediate') or label.endswith('/recovered'):req.update(partition='development',row_order='fixture_native_order')
            w.call(label,req,cost,before,value,ctx);work+=cost
        for epoch in (120,121):
            # Random permutation only: no generated data/model/fitting.
            values=np.random.default_rng(np.random.SeedSequence([17,2,epoch])).permutation(4).tolist()
            call('stream/'+str(epoch),c.stream(),[Array(values,'<i8',[4])],copy.deepcopy(ctx))
        before=copy.deepcopy(ctx);ctx['continuation']=copy.deepcopy(selected);call('continuation_copy',c.copy_state(H,H),ctx['continuation'],before)
        def recovery(key,label):
            for e in (120,121):
                before=copy.deepcopy(ctx);ctx[key]=train(ctx[key]);call(label+'/epoch/'+str(e),c.epoch(len(ctx[key]['ids'].values)),(1,0),before)
        recovery('continuation','continuation');common=metrics(.65);call('continuation_development',c.evaluate(H,2,False),common,copy.deepcopy(ctx))
        units=[]
        for unit in range(H):
            before=copy.deepcopy(ctx);ctx['deleted']=delete(selected,unit);call(f'unit/{unit}/remove',c.copy_state(H,H-1),ctx['deleted'],before)
            immediate=metrics(.71);call(f'unit/{unit}/immediate',c.evaluate(H-1,2,False),immediate,copy.deepcopy(ctx));recovery('deleted',f'unit/{unit}/recovery')
            recovered=metrics(.655);call(f'unit/{unit}/recovered',c.evaluate(H-1,2,False),recovered,copy.deepcopy(ctx))
            ctx['endpoints'].append(dict(immediate=.71,recovered=.655));units.append(dict(id=ids[unit],born=born[unit],immediate_delta=.71-.7,recovered_delta=.655-.65))
        call('endpoint_bookkeeping',c.utility_bookkeeping(H),units,copy.deepcopy(ctx))
        if mutation=='contradict_delta':units[0]['recovered_delta']=99.
        record=dict(fit='fit/candidate/17',units=units,absolute_recovery_epochs=[120,121],feasibility_passed=False,work=work,complete_unit_count=H,reserved_upper=c.utility(H))
        w.call('complete',{'instrumentation':'utility_terminal_receipt'},0,ctx,record,ctx);w.end()
    return w.finish(),w.identity


def check(journal):
    bridge=Bridge(journal,SHAPE,ROWS,mode="engineering_fragment");rw=bridge.raw
    v=journal['stages'][0]['calls'][0]['output']['value']
    need(journal['stages'][0]['name']=='fixture/fragments','fragment stage')
    rw.edit(v['before'],v['grown'],'grow',4);rw.edit(v['grown'],v['deleted'],'delete',8,[0])
    need(v['grown']['next_id']==v['deleted']['next_id']==12,'next_id preserved')
    # Hand-derived probabilities are not claimed: constant vectors exercise
    # reductions/selector arithmetic and physical lineage only.
    cps=v['checkpoints'];scores=[]
    for cp in cps:
        need(type(cp)is dict and set(cp)=={'epoch','state','metrics'},'checkpoint container');rw.metric(cp['metrics'],2,True);scores.append((cp['metrics']['ce'],cp['epoch']))
    winner=min(range(len(cps)),key=lambda x:scores[x]);need(winner==1 and len(rw.array(cps[winner]['state']['ids']))==12,'earliest changing-width tie')
    for group,kind,widths in (('growth_losses','grow',(8,12)),('deletion_losses','delete',(12,11))):
        left,right=v[group];rw.metric(left,2);rw.metric(right,2)
        gain=rw.array(left['losses'])-rw.array(right['losses']);mean=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(2))
        eligible=mean>.002+.5*se if kind=='grow' else -mean<=.002
        need(eligible and (right['ce']+.001*widths[1],widths[1],1)<(left['ce']+.001*widths[0],widths[0],0),'accepted structural fixture')
    survivor=min(v['screened_midpoints'],key=lambda r:(r['ce']+.001*r['width'],r['width'],r['order']))
    need(survivor['order']==2,'screened survivor')
    ids,born=rw.state(v['grown'])
    equal([int(i) for i,b in zip(ids,born) if 5-int(b)>=2],v['eligible_before'])
    equal([int(i) for i,b in zip(ids,born) if 6-int(b)>=2],v['eligible_at'])
    need(v['refusal_extra_cap']==0 and Costs(**SHAPE).decision(8)>v['refusal_extra_cap'],'declined extra budget')
    if len(journal['stages'])==2:
        selected=cps[winner]['state'];fit=dict(arm='candidate',seed=17,selected_state=selected)
        terminal=dict(development=cps[winner]['metrics'])
        result=bridge.utility(journal['stages'][1],fit,terminal,False)
        need(len(result['units'])==12 and any(u['born']==4 for u in result['units']),'all selected/born units')
    return {'fragment_checks':True,'scientific_acceptance':False,'validated_trial_roots':[]}


def main(output):
    from bounded_io import worker_tree
    root=Path(output).absolute()
    budget=worker_tree()
    need(root==budget.root, "bound worker output root")
    configure_budget(budget)
    results=[]
    inv,identity=make(root/'positive');journal=parse_journal(root/'positive',inv,identity,max_bytes=16*1024**2);check(journal)
    results.append(dict(case='positive_full_utility',passed=True,bytes=sum((root/'positive'/p).stat().st_size for p in inv)))
    for case in ('contradict_ce','contradict_accuracy','wrong_slice','next_id_reset','legacy_missing','null_container','probation_boundary','wrong_survivor'):
        inv,identity=make(root/case,case,False)
        try:check(parse_journal(root/case,inv,identity));raise RuntimeError('adversary accepted: '+case)
        except Rejected as exc:
            if case=='next_id_reset':need(str(exc)=='physical IDs','wrong next_id_reset guard')
            results.append(dict(case=case,rejected=True,rejection=str(exc),reachability='shared state physical IDs' if case=='next_id_reset' else 'engineering fragment; not Bridge.fit'))
    # Actual parser rejection under a newly sealed census; original positive
    # fixture remains intact. Keep each failed root and raw bytes for audit.
    for case in ('interrupted_utility','orphan','tampered_receipt','reordered_registry','contradict_delta'):
        dst=root/case;inv,identity=make(dst,'contradict_delta' if case=='contradict_delta' else None)
        # Fresh same-root identities isolate the injected structural fault.
        if case=='interrupted_utility':
            registry=json.loads((dst/'registry.json').read_text())
            cut=next(i for i,r in enumerate(registry['entries']) if r['name'].endswith('/unit/3/recovery/epoch/120'))
            directories=sorted((dst/'calls').iterdir());target=directories[cut]
            intent=json.loads((target/'intent.json').read_text());intent['phase']='open';intent['completed_lower_bound']=0;intent.pop('receipt_sha256')
            write_bytes(target/'intent.json',j(intent));budget.unlink(str((target/'receipt.json').relative_to(root)));budget.rename(str((target/'output.json').relative_to(root)),str((target/'partial.json').relative_to(root)))
            for directory in directories[cut+1:]:budget.rmtree(str(directory.relative_to(root)))
            registry['entries']=registry['entries'][:cut+1];write_bytes(dst/'registry.json',j(registry))
            stage_dir=sorted((dst/'stages').iterdir())[-1];intent=json.loads((stage_dir/'intent.json').read_text());intent['phase']='open';intent.pop('receipt_sha256');write_bytes(stage_dir/'intent.json',j(intent));budget.unlink(str((stage_dir/'receipt.json').relative_to(root)))
            budget.unlink(str((dst/'completion.json').relative_to(root)))
        elif case=='orphan':write_bytes(dst/'orphan.json',b'{}')
        elif case=='tampered_receipt':write_bytes(next((dst/'calls').glob('*/receipt.json')),b'{}')
        elif case=='reordered_registry':
            registry=json.loads((dst/'registry.json').read_text());registry['entries'][0],registry['entries'][1]=registry['entries'][1],registry['entries'][0];write_bytes(dst/'registry.json',j(registry))
        inv={str(p.relative_to(dst)):h(p.read_bytes()) for p in dst.rglob('*') if p.is_file()}
        try:
            parsed=parse_journal(dst,inv,identity)
            if case=='contradict_delta':check(parsed)
            raise RuntimeError('corrupt Journal accepted')
        except Rejected as exc:
            if case=='interrupted_utility':need(str(exc)=='unexpected fields/container','wrong interrupted intent guard')
            results.append(dict(case=case,rejected=True,isolated_fault=True,rejection=str(exc),reachability='exact intent keys' if case=='interrupted_utility' else 'actual parser/utility guard'))
        if case=='interrupted_utility':
            q=quarantine(dst,inv);need(q['scientific_acceptance'] is False and q['accounting_complete'] is False and any(r['status']=='unknown' and r['reserved_proxy']>r['completed_proxy'] for r in q['receipts']),'partial utility quarantine')
    from interface_fixtures import schema_cases,lifecycle_cases
    v=journal['stages'][0]['calls'][0]['output']['value']
    schema_results=schema_cases(v['grown'],v['checkpoints'][1]['metrics'])
    lifecycle_results=lifecycle_cases(root/'engineering-lifecycle')
    # Independent literal handcount, not two calls to the same helper.
    c=Costs(**SHAPE)
    need(c.copy_state(8,12)==6469 and c.copy_state(12,11)==7240 and c.stream()==85 and c.utility_bookkeeping(12)==256 and c.utility(12)==570263,'independent miniature cost map')
    need(journal['total']==583972,'independent full miniature proxy')
    need(len(journal['calls'])==69 and len(journal['stages'][1]['calls'])==68,'independent all-unit call count')
    # Engineering draft exclusion is an explicit API result, never changed into
    # scientific kind by this test. Full lifecycle parser cases are separate.
    need(journal['authority'] is False and journal['accepted_scientific_roots']==[],'engineering exclusion')
    from config_fixtures import run_config_cases
    config_results=run_config_cases()
    need(len(results)==14 and len(schema_results)==6 and len(config_results)==5,'exact executed outcome count')
    need(lifecycle_results['engineering_exclusion'] is True,'lifecycle exclusion outcome')
    roots=[root/'positive']+[root/x['case'] for x in results[1:]]
    retained=sum(len(json.loads((x/'registry.json').read_text())['entries']) for x in roots)
    need(GENERATED=={'calls':422,'snapshots':844} and retained==378,'actual generated/retained counters')
    actual_counts=dict(durable_outcomes=len(results),schema_negatives=len(schema_results),schema_valid_controls=1,engineering_exclusions=1,config_cases=len(config_results),config_negative_entry_assertions=sum(len(x.get('paths',[])) for x in config_results),generated_calls=GENERATED['calls'],generated_snapshots=GENERATED['snapshots'],retained_calls=retained)
    report=dict(actual_counts=actual_counts,config_cases=config_results,expected_counts=dict(durable_outcomes=14,schema_negatives=6,schema_valid_controls=1,engineering_exclusions=1,config_cases=5,config_negative_entry_assertions=16,generated_calls=422,generated_snapshots=844,retained_calls=378),kind='fake-durable-software',cases=results,schema_cases=schema_results,lifecycle_cases=lifecycle_results,independent_edit_proxy=13709,scientific_acceptance=False,validated_trial_roots=[],not_tested=['full Bridge.fit 120-epoch grammar','actual emitter callback execution','external lifecycle process ownership','full four-seed normalized scientific cohort'])
    write_bytes(root/'REPORT.json',(json.dumps(report,indent=2)+'\n').encode(),closure=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args();main(args.output)
