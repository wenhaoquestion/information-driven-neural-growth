"""Bounded stdlib metadata fixture checks, never an experiment or learner smoke."""
import ast, copy, hashlib, importlib.util, json, time
from pathlib import Path
started=time.monotonic()
D=Path(__file__).resolve().parent.parent/'design_v1'
spec=importlib.util.spec_from_file_location('control_contract',D/'validate_control_metadata.py')
v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
H='a'*64
R=v.E14_ROOT
ref=lambda name: {'path':R+'fixture_only/'+name,'sha256':H}
B={'schema':'fair01-external-controls-v1','design_manifest_sha256':H,'input_binding_sha256':hashlib.sha256((D/'INPUT_BINDINGS.json').read_bytes()).hexdigest(),'source_signature_sha256':H,'F19_acceptance_ref':{'path':'formal_verification_20261011/round4/fair_F19/fixture_only.json','sha256':H},'executable_admission_ref':ref('admission.json'),'semantic_validator_ref':ref('semantic.py'),'semantic_validation_receipt_ref':ref('semantic.json'),'main_manifest_ref':ref('main.json'),'records':[],'physical_runs':[],'unknown_overhead_components':['fixture only; no real receipts read']}
for req in [x for x in v.PLAN['fit_execution_order'] if x['kind']=='external_fixed_control']:
    idx=len(B['records']); pid='fixture-'+str(idx)
    cps=[{'epoch':e,'gate_ce':1.0 if e in (5,10) else 2.0,'state_ref':ref(f'{idx}/epoch{e}.json')} for e in v.PLAN['common']['checkpoint_epochs']]
    state=lambda cp: {'epoch':cp['epoch'],'width':req['width'],'allocated_parameters':43*req['width']+6,'state_ref':cp['state_ref']}
    row={k:req[k] for k in ['logical_id','kind','seed','control_id','width','schedule','candidate_dependency']}
    row.update(status='complete_failure_free',request_signature_sha256=v.request_signature(req,H,B['input_binding_sha256']),physical_id=pid,alias_of=None,alias_equivalence_ref=None,standalone_fit_proxy=100,selected={**state(cps[1]),'development_ce':2.0,'development_accuracy':.5},terminal=state(cps[-1]),checkpoints=cps,completed_epochs=120,accepted_births=0,accepted_deletions=0,query_counts={'fit':3000,'gate':25,'development':1,'structural':0},stream_manifest_ref=ref('streams.json'),cost_ledger_ref=ref('cost.json'))
    B['records'].append(row)
    B['physical_runs'].append({'physical_id':pid,'receipt_ref':ref('receipt.json'),'incurred_fit_proxy':100,'outer_seconds':1,'artifact_bytes':10,'failed':False,'unresolved_intent':False})
checks=[]
def positive(name,b):
    result=v.validate(b,H)
    assert result['metadata_passed'] and not result['scientific_acceptance'] and not result['semantic_validation_performed']
    checks.append({'name':name,'passed':True})
def reject(name,mutate):
    b=copy.deepcopy(B); mutate(b)
    try: v.validate(b,H)
    except (ValueError,TypeError,KeyError): checks.append({'name':name,'passed':True}); return
    raise AssertionError('accepted '+name)
positive('valid complete metadata fixture / explicitly no scientific acceptance',B)
a=copy.deepcopy(B); a['records'][0]['alias_of']='20114300/scratch';a['records'][0]['alias_equivalence_ref']=ref('equivalence.json');positive('same-seed fixed8 alias metadata only',a)
reject('absolute reference',lambda b:b['records'][0]['cost_ledger_ref'].update(path='/tmp/x'))
reject('outside role root',lambda b:b['F19_acceptance_ref'].update(path=R+'wrong.json'))
reject('traversal',lambda b:b['records'][0]['cost_ledger_ref'].update(path=R+'../x'))
reject('double slash',lambda b:b['records'][0]['cost_ledger_ref'].update(path=R+'a//b'))
reject('test payload reference',lambda b:b['records'][0]['cost_ledger_ref'].update(path=R+'sat.tst'))
reject('wrong design hash',lambda b:b.update(design_manifest_sha256='b'*64))
reject('wrong source signature',lambda b:b.update(source_signature_sha256='b'*64))
reject('partial controls',lambda b:b['records'].pop())
reject('reordered controls',lambda b:b['records'].reverse())
reject('shared physical among distinct controls',lambda b:b['records'][1].update(physical_id='fixture-0'))
reject('cross-seed alias',lambda b:b['records'][0].update(alias_of='20114301/scratch',alias_equivalence_ref=ref('eq.json')))
reject('cosine alias',lambda b:b['records'][1].update(alias_of='20114300/scratch',alias_equivalence_ref=ref('eq.json')))
reject('fake scratch dependency',lambda b:b['records'][0].update(candidate_dependency='20114300/candidate'))
reject('terminal development query not declared',lambda b:b['records'][0]['terminal'].update(development_ce=2))
reject('extra selected development query',lambda b:b['records'][0]['query_counts'].update(development=2))
reject('wrong earliest minimum tie',lambda b:b['records'][0]['selected'].update(epoch=10,state_ref=b['records'][0]['checkpoints'][2]['state_ref']))
reject('truncated tail',lambda b:b['records'][0].update(completed_epochs=5))
reject('wrong terminal identity',lambda b:b['records'][0]['terminal'].update(state_ref=ref('other.json')))
reject('fixed structure changed',lambda b:b['records'][0].update(accepted_births=1))
reject('nan gate',lambda b:b['records'][0]['checkpoints'][0].update(gate_ce=float('nan')))
reject('boolean numeric',lambda b:b['records'][0]['selected'].update(development_ce=True))
reject('wrong parameter count',lambda b:b['records'][0]['selected'].update(allocated_parameters=694))
reject('failed physical',lambda b:b['physical_runs'][0].update(failed=True))
reject('unresolved physical',lambda b:b['physical_runs'][0].update(unresolved_intent=True))
reject('zero physical cost',lambda b:b['physical_runs'][0].update(incurred_fit_proxy=0))
reject('control subtotal ceiling',lambda b:b['physical_runs'][0].update(incurred_fit_proxy=200_000_000_000))
try: json.loads('{"a":1,"a":2}',object_pairs_hook=v.unique_object)
except ValueError: checks.append({'name':'duplicate JSON keys rejected','passed':True})
else: raise AssertionError('duplicate keys')
for f in D.glob('*.json'): json.loads(f.read_text());checks.append({'name':'parse '+f.name,'passed':True})
ast.parse((D/'validate_control_metadata.py').read_text());checks.append({'name':'validator AST parse','passed':True})
assert len(v.PLAN['fit_execution_order'])==20 and len(v.PLAN['utility_order'])==8
assert v.PLAN['first_block_logical_ids']==[f'20114300/{a}' for a in ['screened','candidate','scratch']]
assert [r['logical_id'] for r in v.PLAN['fit_execution_order'][:3]]==v.PLAN['first_block_logical_ids']
checks.append({'name':'20+8 order / first trio / no actual execution','passed':True})
receipt={'scope':'stdlib metadata fixtures and source syntax only','passed':True,'checks':checks,'check_count':len(checks),'seconds':time.monotonic()-started,'learner_calls':0,'model_calls':0,'NumPy_imports':0,'dataset_or_test_reads':0,'scientific_validation_performed':False,'fixture_receipts_not_materialized_or_rehashed':True,'source_hashes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in D.iterdir() if f.is_file()}}
(Path(__file__).parent/'METADATA_CHECK_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:receipt[k] for k in ['passed','check_count','seconds','learner_calls','dataset_or_test_reads']}))
