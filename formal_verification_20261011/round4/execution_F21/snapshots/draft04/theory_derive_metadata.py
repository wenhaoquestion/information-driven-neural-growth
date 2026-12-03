"""Scalar JSON-length envelope only. No model, arrays, project imports or data."""
import json, time
from pathlib import Path
T=time.perf_counter()
ROOT=Path(__file__).parent
class Ref:
    def __init__(self,shape,dtype='<f8'):
        n=8
        for x in shape:n*=x
        self.value={'id':'f'*64,'dtype':dtype,'shape':shape,'nbytes':n}
def tree(x):
    if isinstance(x,Ref):return {'t':'array','ref':x.value}
    if type(x) is dict:return {'t':'dict','v':[[k,tree(v)] for k,v in sorted(x.items())]}
    if type(x) in (list,tuple):return {'t':'list' if type(x) is list else 'tuple','v':[tree(v) for v in x]}
    return {'t':'atom','v':x}
def size(x):return len(json.dumps({'version':2,'tree':tree(x)},sort_keys=True,separators=(',',':'),allow_nan=False).encode())
# 24 characters covers finite Python binary64 JSON numeric representations.
F=-1.7976931348623157e+308
H=48
state={g:{'w':Ref([36,H],'<i8' if g=='age' else '<f8'),'b':Ref([H],'<i8' if g=='age' else '<f8'),'v':Ref([H,6],'<i8' if g=='age' else '<f8'),'c':Ref([6],'<i8' if g=='age' else '<f8')} for g in ('p','m','v','age')}
state.update(ids=Ref([H],'<i8'),born=Ref([H],'<i8'),next_id=128,step=3000)
ctx=dict(current=state,best=state,alternatives=[state]*5)
category='cached_ranking_and_possible_fallback'
operation=dict(name='fit/screened/20114300/00765/'+category,category=category,reserved=2**63-1,committed_total=2**63-1)
history=dict(epoch=120,ce=F,accuracy=F,width=48,step=3000,state_sha256='f'*64,new_best=False)
rank=dict(event=24,width=48,eligible=48,path='tie_fallback',fallback=False,tolerance=F,minimum_adjacent_gap=F,unit_chunk_size=1)
event=dict(end_epoch=120,event_clock=24,width_before=48,width_after=48,action='continue',screened_keep=1,survivor_orders=[0,4],rank=rank,structural_midpoint_count=4)
data=dict(provenance='existing_landsat_development',split_seed=20114001,training_sha256='f'*64,split_sha256='f'*64,d=36,c=6,n=3102,g=662,v=671,sha256='f'*64,array_sha256=['f'*64]*6,row_order_sha256=['f'*64]*3,preprocessing='saved_fit_only_mean_and_population_std',mean_sha256='f'*64,std_sha256='f'*64)
# shared_metrics fields are checked against current source; extra scalar fields
# are deliberately included so this envelope exceeds the actual dictionary.
development=dict(ce=F,accuracy=F,losses=Ref([671]),correct=Ref([671],'|b1'),predictions=Ref([671],'<i8'))
payload=dict(status='complete_failure_free',arm='screened',seed=20114300,selected_state=state,selected_epoch=120,terminal_epoch=120,terminal_step=3000,history=[history]*25,events=[event]*24,operations=[operation]*765,work=2**63-1,development=development,data=data,selected_state_sha256='f'*64)
lengths=dict(state=size(state),context=size(ctx),one_operation=size(operation),terminal_output=size(dict(value=payload,state={})))
result=dict(schema='E15-theory-static-metadata-envelope-v1',method='stdlib-only mirrored tagged JSON shape; placeholder values overapproximate lengths, never outcomes',assumptions=['765 terminal operations bounded by longest actual category/name and signed63-bit positive charges','25 checkpoint summaries;24 event summaries;18 state refs,width<=48,step<=3000,next_id<=128','finite scalar values use24-character maximum binary64 representation; exact key sets from current engine,real_data,numerics','development includes conservative extra predictions reference'],lengths_bytes=lengths,metadata_cap_bytes=256*1024,terminal_headroom_bytes=256*1024-lengths['terminal_output'],scalar_elapsed_seconds=time.perf_counter()-T,model_calls=0,project_imports=0,numpy_imports=0,raw_data_reads=0)
(ROOT/'METADATA_LIMITS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
