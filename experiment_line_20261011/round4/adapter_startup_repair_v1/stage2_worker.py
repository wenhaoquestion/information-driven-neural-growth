"""Actual tiny Journal smoke. Requires a real inherited WorkerSession.

Engineering selected endpoint is untrained initialization, not a 120-epoch fit.
Only recovery streams use absolute epoch indices 120/121. Never certifies cohort.
"""
import hashlib
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
TRACE=HERE.with_name('adapter_trace_v1')
E07=HERE.with_name('adapter_witness_bridge_v1')
SITE=Path('/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages')

def bootstrap():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('Stage2 requires -I -S -B')
    sys.path[:0]=[str(HERE),str(E07),str(TRACE),str(SITE)]

def run():
    bootstrap()
    from startup_env import verify_environment, child_environment
    startup_metadata = verify_environment(child_environment(HERE/'check_runs/R04_E10_STAGE2_01/attempt'), 'N')
    from attempts import WorkerSession
    from io_bounds import AggregateBudget
    from durability import Journal
    from tiny_synthetic import make_synthetic,require_synthetic
    from frozen_costs import Costs
    import engine
    import numerics as num
    from journal_reader import parse_journal,need,equal,Rejected
    from journal_bridge import Bridge,Cursor
    from numerical_audit import audit
    budget=AggregateBudget.from_environment()
    need(budget is not None,'Stage2 aggregate budget missing')
    session=WorkerSession.from_handoff(budget=budget)
    cap=session.trial('E08-stage2-selected-initialization',fixture=True)
    sources=session.claim['spec']['sources']
    data=make_synthetic();require_synthetic(data,17);num.verify_source_bindings()
    c=Costs(d=2,c=6,n=4,g=2,v=2)
    config=dict(task='E08-stage2-engineering-only',algorithm=engine.CONFIG,fixture=data.specification(),seeds=[17])
    journal=Journal(cap.root/'journal',sources,config,execution=cap,cap=278456,
                    deadline_seconds=80,storage_limit=12*1024**2,max_calls=64,max_stages=4)
    journal.enroll(dict(kind='engineering-smoke',selected_endpoint='untrained-init',full_cohort=False,absolute_epochs=[120,121]))
    ctx=dict(selected=None,development=None)
    journal.begin_stage('engineering/selected',{'seed':17,'initial_width':8,'not_fitted':True})
    def initialize(progress):
        ctx['selected']=num.init(17,8,2,6)
        for x,y in ((data.x,data.y),(data.gate_x,data.gate_y),(data.dev_x,data.dev_y)):
            num._data(ctx['selected'],x,y)
        return ctx['selected'],c.init(8)
    selected=journal.call('engineering/selected/init',c.init(8),{'operation':'init'},initialize,state_provider=lambda:ctx)
    def metrics(progress):
        ctx['development']=num.shared_metrics(selected,data.dev_x,data.dev_y)
        return ctx['development'],c.development(8)
    development=journal.call('engineering/selected/development',c.development(8),{'operation':'development','partition':'development','row_order':'fixture_native_order'},metrics,state_provider=lambda:ctx)
    journal.call('engineering/selected/complete',0,{'instrumentation':'untrained_endpoint'},lambda progress:({'engineering_only':True},0),state_provider=lambda:ctx)
    journal.finish_stage('engineering/selected','engineering/selected/complete')
    fit=dict(name='fit/candidate/17',arm='candidate',seed=17,selected_state=selected,development=development)
    engine._utility_model(data,journal,c,fit,False)
    journal.complete(['engineering/selected/complete','utility/candidate/17/complete'])
    inventory={str(p.relative_to(journal.root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in journal.root.rglob('*') if p.is_file()}
    parsed=parse_journal(journal.root,inventory,journal._identity,max_bytes=12*1024**2)
    rows={k:hashlib.sha256(('E08-tiny-native/'+k).encode()).hexdigest() for k in ('fit','gate','development')}
    bridge=Bridge(parsed,dict(d=2,c=6,n=4,g=2,v=2),rows,mode='engineering_fragment')
    preparation=parsed['stages'][0]
    equal(preparation['name'],'engineering/selected')
    equal(preparation['request'],{'seed':17,'initial_width':8,'not_fitted':True})
    equal([x['name'] for x in preparation['calls']],['engineering/selected/init','engineering/selected/development','engineering/selected/complete'])
    cur=Cursor(preparation,dict(selected=None,development=None))
    def initialized(ctx,value,out):
        bridge.raw.state(value);ctx['selected']=value;return ctx
    selected_ref=cur.take({'operation':'init'},2123,changed=initialized)
    def evaluated(ctx,value,out):
        bridge.raw.metric(value,2,True);ctx['development']=value;return ctx
    development_ref=cur.take({'operation':'development','partition':'development','row_order':'fixture_native_order'},2086,changed=evaluated)
    equal(cur.take({'instrumentation':'untrained_endpoint'},0),{'engineering_only':True});cur.done()
    for row,cost in zip(preparation['calls'],(2123,2086,0)):
        need(row['core']['reserved']==cost,'preparation reservation')
    try:
        Bridge(parsed,dict(d=2,c=6,n=4,g=2,v=2),rows).reconstruct()
        raise RuntimeError('incomplete cohort reconstructed')
    except Rejected as exc:
        need(str(exc)=='bound values differ','wrong incomplete cohort rejection')
        cohort_rejection=str(exc)
    utility=bridge.utility(parsed['stages'][1],dict(arm='candidate',seed=17,selected_state=selected_ref),dict(development=development_ref),False)
    audit_result=audit(bridge.raw,utility,development_ref,data)
    need(c.init(8)==2123 and c.development(8)==2086 and c.utility(8)==274247,'independent literal proxy check')
    need(parsed['total']==278456 and len(parsed['calls'])==51 and len(parsed['stages'][1]['calls'])==48,'independent source call/cost count')
    need(len(utility['units'])==8,'all selected units required')
    session.finish(dict(success=True,startup_metadata=startup_metadata,kind='engineering-only',journal_root=str(journal.root),
                        incomplete_cohort_rejection=cohort_rejection,calls=51,snapshots=102,actual_training_epochs=18,batches_per_epoch=1,
                        proxy=278456,audit=audit_result,scientific_acceptance=False,
                        validated_trial_roots=[],full_fit_covered=False,full_cohort=False))

if __name__=='__main__':run()
