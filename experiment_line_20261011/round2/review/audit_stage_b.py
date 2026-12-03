"""Independent dynamic screen, shadow-isolation, and accounting checks."""
import os,sys
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import hashlib,json,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'code'))
import controller as a
rng=np.random.default_rng(230101)
x=rng.normal(size=(96,16));y=rng.integers(0,10,len(x));gate=rng.normal(size=(43,16));gy=rng.integers(0,10,len(gate))
base=dict(epochs=15,batch=24,initial_width=8,max_width=24,min_width=4,probation=0)

def check_decisions(r):
    for event in r['events']:
        rows=event['candidates'];base_loss=np.asarray(rows[0]['losses']);eligible=[]
        for row in rows:
            gain=base_loss-np.asarray(row['losses']);mean=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(len(gain)))
            ok=row['kind']=='continue' or (row['kind']=='grow' and mean>r['config']['growth_margin']+r['config']['se_multiplier']*se) or (row['kind']=='delete' and -mean<=r['config']['deletion_tolerance'])
            score=np.mean(row['losses'])+r['config']['width_penalty']*row['width']
            assert row['eligible']==ok
            if ok:eligible.append((score,row['width'],row['order']))
        assert min(eligible)[2]==event['selected_order']
        screen=event['screen']
        if screen:
            ranking=sorted(screen['midpoint'][1:],key=lambda row:(row['ce']+r['config']['width_penalty']*row['width'],row['width'],row['order']))
            survivors=[0]+[row['order'] for row in ranking[:screen['keep']]]
            assert survivors==screen['survivor_orders']
            assert set(row['order'] for row in rows)==set(survivors)
            if 'shadow_full_winner_order' in screen:
                sr=screen['shadow_all_final'];elig=[(row['score'],row['width'],row['order']) for row in sr if row['eligible']]
                winner=min(elig)[2]
                assert winner==screen['shadow_full_winner_order']
                assert screen['missed_full_winner']==(winner not in survivors)
                cont=sr[0]['score']
                assert screen['excluded_beneficial_orders']==[row['order'] for row in sr if row['order'] not in survivors and row['eligible'] and row['score']<cont]
    assert r['cost']['total_work']==sum(r['cost']['work'].values())
    assert r['structural_work']==sum(v for k,v in r['cost']['work'].items() if k not in ['fit','initialization','monitor'])

runs={};instrument=[];original_train=a.train

def wrapped(s,xv,yv,batches,lr,cfg,ledger,key='fit',cap=None):
    bs=list(batches);before=a.model_digest(s);result=original_train(s,xv,yv,bs,lr,cfg,ledger,key,cap)
    if key.startswith('branch_'):instrument.append(dict(key=key,start=before,stream=[a.digest(xv[ids]) for ids in bs],visits=sum(len(ids) for ids in bs),width=a.width(s)))
    return result

a.train=wrapped
for mode,keep,shadows in [('original',0,False),('cached',0,False),('cached',1,False),('cached',1,True),('cached',2,False),('cached',2,True)]:
    tag=f'{mode}_q{keep}_shadow{shadows}';instrument.clear();r,s,snaps=a.run(982101,'adaptive_full',.003,x,y,gate,gy,base|dict(rank_mode=mode,screen_keep=keep,shadows=shadows))
    check_decisions(r);runs[tag]=(r,s,snaps,list(instrument));(HERE/(tag+'.json')).write_text(json.dumps(r,indent=2))
a.train=original_train

def assert_same(l,r):
    assert l[0]['final_model_sha256']==r[0]['final_model_sha256']
    for group in ['p','m','v','age']:
        for k in l[1][group]:np.testing.assert_array_equal(l[1][group][k],r[1][group][k])
    for k in ['ids','born']:np.testing.assert_array_equal(l[1][k],r[1][k])
    assert l[1]['step']==r[1]['step'] and l[1]['next_id']==r[1]['next_id']
    for k in l[2]:np.testing.assert_array_equal(l[2][k],r[2][k])
    assert [(e['action'],e['selected_order'],e['width_after']) for e in l[0]['events']]==[(e['action'],e['selected_order'],e['width_after']) for e in r[0]['events']]

assert_same(runs['original_q0_shadowFalse'],runs['cached_q0_shadowFalse'])
for q in [1,2]:
    prod=runs[f'cached_q{q}_shadowFalse'];shadow=runs[f'cached_q{q}_shadowTrue'];assert_same(prod,shadow)
    assert prod[0]['cost']==shadow[0]['cost']
    assert prod[0]['shadow_cost']['total_work']==0 and shadow[0]['shadow_cost']['total_work']>0
    # Every first-epoch candidate receives exact same input arrays/order and all
    # completed second epochs likewise, including observer-only branches.
    calls=shadow[3];cursor=0
    for event in shadow[0]['events']:
        count=len(event['screen']['midpoint']);first=calls[cursor:cursor+count];second=calls[cursor+count:cursor+2*count];cursor+=2*count
        assert len(first)==len(second)==count
        assert all(call['stream']==first[0]['stream'] for call in first)
        assert all(call['stream']==second[0]['stream'] for call in second)
        assert all(call['visits']==len(y) for call in first+second)
    assert cursor==len(calls)
    # Production first-epoch costs for every branch + survivor second epoch
    # must equal all branch-ledger charges. Shadows charge only omitted suffixes.
    expected={};expected_shadow={}
    for e in shadow[0]['events']:
        mid={row['order']:row for row in e['screen']['midpoint']}
        for row in e['screen']['shadow_all_final']:
            key='branch_'+row['kind'];first=mid[row['order']]['fit_work'];second=row['fit_work']-first
            expected[key]=expected.get(key,0)+first
            target=expected if row['order'] in e['screen']['survivor_orders'] else expected_shadow
            target[key]=target.get(key,0)+second
    for k,v in expected.items():assert v==shadow[0]['cost']['work'][k]
    for k,v in expected_shadow.items():assert v==shadow[0]['shadow_cost']['work'][k]
res=dict(original_cached_full_state_equal=True,shadow_production_full_state_equal=True,production_cost_identical_with_shadows=True,actual_branch_input_streams_equal=True,midpoint_survivor_final_and_shadow_decisions_reconstructed=True,branch_accounting_reconstructed=True,trajectories=len(runs),events=sum(len(v[0]['events']) for v in runs.values()),source_sha256=hashlib.sha256(pathlib.Path(a.__file__).read_bytes()).hexdigest())
(HERE/'stage_b_audit.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
