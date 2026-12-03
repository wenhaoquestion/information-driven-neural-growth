"""Independent synthetic audit of the resource-v4 compact receipt cache.
No experiment imports, model arithmetic, or test data access.
"""
import ast,copy,hashlib,json,os,pathlib,tempfile,time
Path=pathlib.Path
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];CONTROL=PROJECT/'research/continuous_20261012';HERE=ROOT/'resource_amendment_v4';SOURCE=HERE/'study.py'
def guard():
 assert not (CONTROL/'STOP.json').exists();c=json.loads((CONTROL/'CONTROL.json').read_text());assert c['mode']=='active' and c['round']=='round04'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
guard();tic=time.perf_counter();tree=ast.parse(SOURCE.read_text());defs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
base=ast.parse((HERE/'storage_only_draft_v1/study.py').read_text());old={n.name:n for n in base.body if isinstance(n,ast.FunctionDef)}
# Permit exactly the two read(receipt) -> receipt_metadata(receipt) substitutions.
class ReadReplacement(ast.NodeTransformer):
 def visit_Call(self,node):
  self.generic_visit(node)
  if isinstance(node.func,ast.Name) and node.func.id=='receipt_metadata':node.func.id='read'
  return node
for name,node in old.items():
 candidate=copy.deepcopy(defs[name])
 if name in ['all_work','require_resolved_work']:candidate=ReadReplacement().visit(candidate)
 assert ast.dump(candidate)==ast.dump(node),name
assert set(defs)-set(old)=={'receipt_metadata'}
ENV=dict(Path=Path,json=json,hashlib=hashlib,copy=copy)
exec(compile(ast.Module(body=[defs[n] for n in ['read','sha','receipt_metadata','all_work','require_resolved_work']],type_ignores=[]),str(SOURCE),'exec'),ENV)
BASE=dict(ENV)
exec(compile(ast.Module(body=[old[n] for n in ['all_work','require_resolved_work']],type_ignores=[]),'original-guards','exec'),BASE)
checks=[];container=HERE/'independent_cache_fixtures';container.mkdir(exist_ok=True)
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True))
def reject(fn):
 try:fn()
 except (AssertionError,FileNotFoundError,KeyError,TypeError,json.JSONDecodeError,UnicodeDecodeError) as e:return type(e).__name__+': '+str(e)
 raise AssertionError('accepted invalid receipt')
def fixture(root):
 ENV.update(ROOT=root,_RECEIPT_METADATA_CACHE={});BASE.update(ROOT=root)
 d=root/'results/pilot_dynamic';d.mkdir(parents=True);p=d/'screened_s1.json';m=p.with_suffix('.npz');cp=d/'screened_s1_checkpoints.npz';m.write_bytes(b'model ABC');cp.write_bytes(b'checkpoint ABC')
 record={'stem':'screened_s1','request':{'arm':'screened','width':8,'nested':{'sequence':[1,2]}},'seed':1,'state_file_sha256':sha(m),'checkpoint_file_sha256':sha(cp),'segment_work':7,'result':{'unneeded':[1.234]*1024}}
 intent={'affordable':True,'stem':record['stem'],'request':copy.deepcopy(record['request']),'seed':1,'reserved_upper_work':9};dump(p,record);dump(d/'budget_reservations.json',[intent]);return p,record,intent,m,cp

def run(name,fn):
 guard()
 with tempfile.TemporaryDirectory(dir=container) as tmp:
  root=Path(tmp);args=fixture(root);note=fn(root,*args)
 checks.append({'name':name,'passed':True,'detail':note})
def baseline(root,p,r,i,m,cp):
 for _ in range(3):assert ENV['all_work']()==BASE['all_work']()==7;assert ENV['require_resolved_work']()==BASE['require_resolved_work']() is None
 assert set(ENV['receipt_metadata'](p))=={'stem','request','seed','state_file_sha256','checkpoint_file_sha256','segment_work'}
 return 'same accepted receipts and cost, exactly six cached fields'
run('baseline_equivalence_and_compact_fields',baseline)
def same_stat(root,p,r,i,m,cp):
 ENV['require_resolved_work']();oldstat=p.stat();r['segment_work']=8;dump(p,r);os.utime(p,ns=(oldstat.st_atime_ns,oldstat.st_mtime_ns));assert p.stat().st_size==oldstat.st_size and p.stat().st_mtime_ns==oldstat.st_mtime_ns
 assert ENV['all_work']()==BASE['all_work']()==8;ENV['require_resolved_work']();r['request']['width']=9;dump(p,r);os.utime(p,ns=(oldstat.st_atime_ns,oldstat.st_mtime_ns));assert p.stat().st_size==oldstat.st_size
 return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
run('same_size_restored_mtime_cost_and_request_changes',same_stat)
def poisoning(root,p,r,i,m,cp):
 got=ENV['receipt_metadata'](p);got['segment_work']=9;got['request']['width']=9;got['request']['nested']['sequence'].append(3)
 again=ENV['receipt_metadata'](p);assert again['segment_work']==7 and again['request']==r['request'];ENV['require_resolved_work']();return 'deeply nested returned dict/list mutations cannot change cached receipt'
run('deep_copy_prevents_mutable_return_poisoning',poisoning)
def malformed(root,p,r,i,m,cp):
 ENV['require_resolved_work']();p.write_text('{malformed');a=reject(ENV['require_resolved_work']);b=reject(BASE['require_resolved_work']);reject(ENV['all_work']);dump(p,r);ENV['require_resolved_work']();return [a,b,'valid restoration accepted']
run('malformed_json_after_warmup_rejected',malformed)
def missing(root,p,r,i,m,cp):
 ENV['require_resolved_work']();p.unlink();return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work']),reject(lambda:ENV['receipt_metadata'](p))]
run('missing_receipt_never_served_from_cache',missing)
def unres(root,p,r,i,m,cp):
 ENV['require_resolved_work']();new=copy.deepcopy(i);new['stem']='screened_s2';new['seed']=2;dump(p.parent/'budget_reservations.json',[i,new]);return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
run('new_unresolved_affordable_intent_seen_after_warmup',unres)
def mutate_npz(which):
 def check(root,p,r,i,m,cp):
  ENV['require_resolved_work']();path=m if which=='model' else cp;stat=path.stat();payload=path.read_bytes();path.write_bytes(payload[:-1]+b'D');os.utime(path,ns=(stat.st_atime_ns,stat.st_mtime_ns));assert path.stat().st_size==stat.st_size and path.stat().st_mtime_ns==stat.st_mtime_ns
  return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
 return check
run('model_npz_hash_is_fresh_at_same_size_mtime',mutate_npz('model'));run('checkpoint_npz_hash_is_fresh_at_same_size_mtime',mutate_npz('checkpoint'))
def invalidwork(root,p,r,i,m,cp):
 ENV['require_resolved_work']();errors=[]
 for value in [0,-1,10,float('nan')]:r['segment_work']=value;dump(p,r);errors.append(reject(ENV['require_resolved_work']));reject(BASE['require_resolved_work'])
 return errors
run('nonpositive_overreserved_and_nan_work_rejected',invalidwork)
def pathiso(root,p,r,i,m,cp):
 ENV['require_resolved_work']();other=root/'results/other'/p.name;r2=copy.deepcopy(r);r2['segment_work']=3;dump(other,r2);assert ENV['receipt_metadata'](p)['segment_work']==7 and ENV['receipt_metadata'](other)['segment_work']==3;assert ENV['all_work']()==BASE['all_work']()==10;return 'identical filenames across stages use separate resolved-path keys'
run('path_key_isolation',pathiso)
def utf(root,p,r,i,m,cp):
 ENV['require_resolved_work']();p.write_bytes(json.dumps(r).encode('utf-16'));return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
run('non_utf8_mutation_rejected',utf)
def missingfield(root,p,r,i,m,cp):
 ENV['require_resolved_work']();del r['seed'];dump(p,r);return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
run('missing_required_field_not_filled_from_stale_cache',missingfield)
def partial(root,p,r,i,m,cp):
 ENV['require_resolved_work']();dump(root/'results/other/partial_lost.json',{'known_work':1});return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
run('global_partial_residue_still_blocks',partial)
def failure(root,p,r,i,m,cp):
 ENV['require_resolved_work']();dump(root/'results/failure_lost.json',{'unknown_work':True});return [reject(ENV['require_resolved_work']),reject(BASE['require_resolved_work'])]
run('global_failure_receipt_still_blocks',failure)
def selector(root,p,r,i,m,cp):
 ENV['require_resolved_work']();d=root/'results/select_dynamic';dump(d/'selection_reservation.json',{'affordable':True,'reserved_work':648});errors=[reject(ENV['require_resolved_work'])];dump(d/'selection.json',{'chosen':'synthetic'});dump(d/'completion.json',{'selection_work':648,'files':{'selection.json':sha(d/'selection.json')}});ENV['require_resolved_work']();assert ENV['all_work']()==BASE['all_work']()==655;dump(d/'selection.json',{'chosen':'changed'});errors.append(reject(ENV['require_resolved_work']));return errors
run('selector_intent_completion_cost_and_hashes_remain_fresh',selector)
manifest=json.loads((HERE/'DRAFT_MANIFEST.json').read_text())
for name,h in manifest['files'].items():assert sha(HERE/name)==h,name
out={'status':'passed','study_sha256':sha(SOURCE),'protocol_sha256':sha(HERE/'PROTOCOL.md'),'draft_manifest_sha256':sha(HERE/'DRAFT_MANIFEST.json'),'original_storage_only_study_sha256':sha(HERE/'storage_only_draft_v1/study.py'),'checks':checks,'narrow_delta_ast_verified':True,'all_other_functions_ast_identical_to_storage_only_draft':True,'model_imports':0,'training_updates':0,'forward_calls':0,'test_payload_access':False,'seconds':time.perf_counter()-tic,'script_sha256':sha(__file__)}
output=ROOT/'review/RECEIPT_CACHE_AUDIT.json';assert not output.exists();output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
