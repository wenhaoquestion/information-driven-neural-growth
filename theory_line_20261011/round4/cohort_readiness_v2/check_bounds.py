"""Independent stdlib scalar/descriptor checks. No arrays, Journal or model imports.

Descriptors are conservative grammar supersets, not fake scientific records.
Each dimension is checked independently; coattainment is never asserted.
"""
from pathlib import Path
import hashlib
import json
import time

START = time.perf_counter()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTROL = ROOT / 'research/continuous_20261012'
assert not (CONTROL / 'STOP.json').exists()
assert json.loads((CONTROL / 'CONTROL.json').read_text())['mode'] == 'active'
def enc(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()
def atom(x): return {'t': 'atom', 'v': x}
def seq(xs): return {'t': 'list', 'v': xs}
def mapping(d): return {'t': 'dict', 'v': [[k,d[k]] for k in sorted(d)]}
def array(shape, dtype='<f8'):
    n = 1
    for d in shape: n *= d
    return {'t':'array','ref':{'id':'0'*64,'dtype':dtype,'shape':shape,'nbytes':n*(1 if dtype=='|b1' else 8)}}
def state(h=48):
    shape = {'w':[36,h],'b':[h],'v':[h,6],'c':[6]}
    d = {group:mapping({k:array(v,'<i8' if group=='age' else '<f8') for k,v in shape.items()}) for group in ('p','m','v','age')}
    d.update(ids=array([h],'<i8'),born=array([h],'<i8'),step=atom(3050),next_id=atom(128))
    return mapping(d)
def measure(tree):
    nodes=members=0; depth_max=0
    def walk(x, depth):
        nonlocal nodes,members,depth_max
        nodes+=1; depth_max=max(depth,depth_max)
        if x['t'] in ('array','scalar'): members+=1
        elif x['t']=='dict':
            for _,v in x['v']: walk(v,depth+1)
        elif x['t'] in ('list','tuple'):
            for v in x['v']: walk(v,depth+1)
    walk(tree,0)
    return {'nodes':nodes,'depth':depth_max,'members':members,'bytes':len(enc({'version':2,'tree':tree}))}

# Generous closed source-field superset: every row has <=16 fields, every event
# <=32 including its rank mapping. Name/category lengths are preflight constraints.
F=atom(-1.7976931348623157e308); I=atom(2**256-1); small=atom(3050)
def scalar_fields(count): return {f'field_{i:02d}':F for i in range(count)}
ctx=mapping({'current':state(),'best':state(),'alternatives':seq([state()]*5)})
rankmeta=mapping({**scalar_fields(7),'tolerance':array([])})
event=mapping({**scalar_fields(30),'survivor_orders':seq([small]*2),'rank':rankmeta})
checkpoint=mapping({**scalar_fields(6),'state_sha256':atom('0'*64)})
operation=mapping({'name':atom('x'*80),'category':atom('x'*48),'reserved':I,'committed_total':I})
metric=mapping({'losses':array([671]),'correct':array([671],'|b1'),'ce':F,'accuracy':F})
fixture=mapping({**scalar_fields(6),'provenance':atom('generated_synthetic_only'),'sha256':atom('0'*64)})
terminal=mapping({**scalar_fields(9),'selected_state':state(),'development':metric,
                  'history':seq([checkpoint]*25),'events':seq([event]*24),
                  'operations':seq([operation]*765),'fixture':fixture,'selected_state_sha256':atom('0'*64)})
row=mapping({**scalar_fields(14),'state':state(),'losses':array([662])})
rank=seq([seq([seq([F,small,small])]*48),array([3102]),rankmeta])
proposal=seq([array([5,6]),mapping({**scalar_fields(5),'singular_values':seq([F]*6),'matrix_sha256':atom('0'*64)})])
utilityctx=mapping({'selected':state(20),'continuation':state(20),'deleted':state(19),'endpoints':seq([mapping({'immediate':F,'recovered':F})]*20)})
utility=mapping({**scalar_fields(6),'fit':atom('x'*32),'absolute_recovery_epochs':seq([small]*2),'units':seq([mapping(scalar_fields(4))]*20)})
shapes={'fit_before':ctx,'fit_terminal':mapping({'state':mapping({}),'value':terminal}),
        'utility_terminal':mapping({'state':utilityctx,'value':utility})}
for name,value in [('shortlist',seq([row]*2)),('rank',rank),('proposal',proposal),
                   ('checkpoint',mapping({'record':checkpoint,'checkpoint':state(),'gate_losses':array([662]),'gate_correct':array([662],'|b1')})),
                   ('old_stream',seq([array([128],'<i8')]*24+[array([30],'<i8')])),
                   ('whole_stream',array([3102],'<i8'))]:
    shapes[name]=mapping({'state':ctx,'value':value})
trees={k:measure(v) for k,v in shapes.items()}
assert all(x['nodes']<=8192 and x['depth']<=12 and x['members']<=256 for x in trees.values())
# Byte sizes for deliberately overlarge names/field supersets are diagnostics;
# the v1 source-specific byte upper remains separately pinned, not rederived.

N=6289; G=N+122; STAGES=21; V=G+N+2*STAGES+1
refs=18*47992+2216+1456
lower=18*(12*1092+4*24+8*(31*5+31))*131
objects=10*8+15*2296+14*560+123+1880+488
pack=129899408+9293660+488*3102*8
log=objects*628
success=176093338+pack+log+N*(4096+32768)+49283072
assert (refs,lower,objects,pack,log,success)==(867528,34634304,44851,151303276,28166428,636683810)
# Concrete finite requests/receipts. 64 counters x 64-byte keys, <=256-bit
# integer or <=24-char finite float representation; choose longer integer form.
counter={('c'*60+f'{i:04d}'):2**256-1 for i in range(64)}
digest='0'*64
core={'schema':2,'sequence':N,'name':'x'*80,'request':{'payload':'x'*1008},'stage':'x'*32,
      **{k:digest for k in ('request_sha256','cohort_sha256','plan_sha256','sources_sha256','config_sha256','previous_closed_intent_sha256')},
      'reserved':2**63-1,'committed_before':2**63-1,'before':{'json':digest}}
assert len(enc(core['request']))<=1024
intent={'core':core,'core_sha256':digest,'phase':'closed','completed_lower_bound':2**63-1,'receipt_sha256':digest}
receipt={'schema':2,'core_sha256':digest,'name':'x'*80,'sequence':N,'actual_charge':2**63-1,'completed_before':2**63-1,'completed_after':2**63-1,
         'output':{'json':digest},'io_call_delta_through_before_receipt':counter,'io_observed_through_before_receipt':counter,'io_scope':'x'*160}
assert len(enc(intent))<4096 and len(enc(receipt))<32768
res={'scope':'stdlib scalar/descriptor check, no target imports or payloads',
     'key_independent_arithmetic':{'references':refs,'readback_lower_bytes':lower,'objects':objects,'pack_bytes':pack,'admission_bytes':log,'conditional_success_bytes':success},
     'tree_supersets':trees,'successful_tree_contract':{'max_nodes':8192,'max_depth':12,'max_members':256,'default_limits_retained':[32768,32,4096]},
     'custom_metadata_contract':{'request_ascii_json_bytes':1024,'counter_maps_per_receipt':2,'keys_per_map':64,'key_ascii_bytes':64,'int_bits':256,'name_ascii_bytes':80,'stage_ascii_bytes':32,'intent_upper_sample_bytes':len(enc(intent)),'receipt_upper_sample_bytes':len(enc(receipt))},
     'file_read_accounting':{'success_files_with_lock':4*N+2*STAGES+9,'strict_pool_guards':G,'journal_validation_passes':V,'first_stage_intent_reread_upper':V*512*1024,'conditional_full_file_read_upper':V*(success+512*1024),'pool_payload_hash_upper':G*pack+2645111024+2*pack,'snapshot_read_hash_upper':V*176093338},
     'time_rss_guarantee':False,'elapsed_seconds':time.perf_counter()-START}
print(json.dumps(res,indent=2,sort_keys=True))
