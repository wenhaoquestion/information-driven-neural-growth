"""Isolated cache/receipt equivalence check; AST-extracted functions, no model import."""
import ast,copy,hashlib,json,os,time
from pathlib import Path
from collections import Counter
from types import SimpleNamespace

PROJECT=Path(__file__).resolve().parents[3]
REVIEW=Path(__file__).resolve().parent
CONTROL=PROJECT/'research/continuous_20261012'
assert json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
assert not (CONTROL/'STOP.json').exists()
SOURCE=PROJECT/'experiment_line_20261011/round4/pretest_snapshot_v4/files/experiment_line_20261011/round4/resource_amendment_v4/study.py'
BASELINE=PROJECT/'experiment_line_20261011/round4/resource_amendment_v4/original_v3/study.py'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(SOURCE)=='2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344'
assert sha(BASELINE)=='f51805a2430be89b4b6af21cb622392af9828e03392f579a8bad141d2cff4a51'
started=time.perf_counter();reads=Counter();read_bytes=0;written_bytes=0;receipt_parses=0;checks=[]
class TrackedPath(type(Path())):
    def read_bytes(self):
        global read_bytes
        b=super().read_bytes();reads[str(self)]+=1;read_bytes+=len(b);return b
def loads(payload):
    global receipt_parses
    result=json.loads(payload)
    if isinstance(result,dict) and 'large_history' in result:receipt_parses+=1
    return result
F=REVIEW/'r04_v4_cache_fixtures';F.mkdir(exist_ok=False)
names={'read','sha','receipt_metadata','all_work','require_resolved_work'}
def load_functions(path):
    tree=ast.parse(path.read_text())
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    env={'Path':TrackedPath,'hashlib':hashlib,'json':SimpleNamespace(loads=loads),'copy':copy,'ROOT':F,'_RECEIPT_METADATA_CACHE':{}}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
    return env,tree
v4,t4=load_functions(SOURCE);v3,t3=load_functions(BASELINE)
class Normalize(ast.NodeTransformer):
    def visit_Name(self,node):
        if node.id=='receipt_metadata':return ast.copy_location(ast.Name(id='read',ctx=node.ctx),node)
        return node
for name in ['all_work','require_resolved_work']:
    new=next(n for n in t4.body if isinstance(n,ast.FunctionDef) and n.name==name)
    old=next(n for n in t3.body if isinstance(n,ast.FunctionDef) and n.name==name)
    assert ast.dump(Normalize().visit(copy.deepcopy(new)))==ast.dump(old)
checks.append('Both changed guard/work functions AST-identical to V3 after reader-name substitution')
def put(p,value):
    global written_bytes
    b=value if isinstance(value,bytes) else json.dumps(value,sort_keys=True).encode()
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);written_bytes+=len(b)
def outcome(env):
    try:env['require_resolved_work']();return 'pass'
    except (AssertionError,KeyError,ValueError,TypeError,FileNotFoundError,UnicodeDecodeError):return 'reject'
def same(label,expect):
    assert outcome(v4)==outcome(v3)==expect,label
    checks.append(label)
d=F/'results/pilot_dynamic';d.mkdir(parents=True)
stem='fixed_h8_lr0.01_constant_s1';p=d/(stem+'.json');model=p.with_suffix('.npz');cp=d/(stem+'_checkpoints.npz')
put(model,b'SYNTHETIC MODEL');put(cp,b'SYNTHETIC CHECKPOINT')
r={'stem':stem,'request':{'arm':'fixed','width':8,'nested':{'seeds':[1,2]}},'seed':1,'state_file_sha256':sha(model),
   'checkpoint_file_sha256':sha(cp),'segment_work':7,'large_history':list(range(1000))}
intent={'affordable':True,'stem':stem,'request':copy.deepcopy(r['request']),'seed':1,'reserved_upper_work':9}
put(p,r);put(d/'budget_reservations.json',[intent]);same('cold guard accepts complete receipt','pass')
cached=v4['_RECEIPT_METADATA_CACHE'][str(p.resolve())][1]
assert set(cached)=={'stem','request','seed','state_file_sha256','checkpoint_file_sha256','segment_work'}
assert 'large_history' not in cached
checks.append('Exactly six guard fields retained; full scientific history omitted from cache')
before_reads=reads[str(p)];before_parses=receipt_parses
for _ in range(3):assert v4['all_work']()==7
assert reads[str(p)]==before_reads+3 and receipt_parses==before_parses
checks.append('Every warm work read rereads bytes; identical digest avoids reparsing')
meta=v4['receipt_metadata'](p);meta['request']['nested']['seeds'].append(999);meta['request']['width']=500;meta['segment_work']=0
assert v4['receipt_metadata'](p)==cached and cached['request']==r['request'] and cached['segment_work']==7
same('Nested/scalar mutation of returned metadata cannot poison future guard or cost','pass')
counts={str(q):reads[str(q)] for q in [p,model,cp]};v4['require_resolved_work']()
assert all(reads[str(q)]==counts[str(q)]+1 for q in [p,model,cp])
checks.append('Warm guard rereads receipt and hashes both model and checkpoint afresh')
st=p.stat();changed=copy.deepcopy(r);changed['segment_work']=8;put(p,changed);os.utime(p,ns=(st.st_atime_ns,st.st_mtime_ns))
assert p.stat().st_size==st.st_size and p.stat().st_mtime_ns==st.st_mtime_ns
assert v4['all_work']()==v3['all_work']()==8
same('Same-size/same-mtime content change invalidates cache and updates charged work','pass')
put(p,r)
for q in [model,cp]:
    original=q.read_bytes();put(q,original.replace(b'SYNTHETIC',b'CORRUPTED'));same('Warm guard rejects changed '+q.name,'reject');put(q,original)
for name in ['stem','request','seed']:
    altered=copy.deepcopy(r);altered[name]='wrong' if name!='seed' else 2;put(p,altered)
    same('Changed receipt identity rejected: '+name,'reject')
for work in [0,-1,10]:
    altered=copy.deepcopy(r);altered['segment_work']=work;put(p,altered)
    same('Work outside positive reserved bound rejected: '+str(work),'reject')
for name in ['stem','request','seed','state_file_sha256','checkpoint_file_sha256','segment_work']:
    altered=copy.deepcopy(r);del altered[name];put(p,altered)
    same('Missing required metadata fails closed: '+name,'reject')
for label,b in [('malformed JSON',b'{bad'),('non-UTF8 JSON',json.dumps(r).encode('utf-16'))]:
    put(p,b);same(label+' cannot reuse warm cached value','reject')
put(p,r);v4['require_resolved_work']();p.unlink();same('Deleted receipt remains globally unresolved despite cache','reject');put(p,r)
partial=d/('partial_'+stem+'.json');put(partial,{'segment_work':3})
assert v4['all_work']()==v3['all_work']()==10
same('Partial cost included and orphan partial globally blocks progress','reject');partial.unlink()
failure=F/'results/failure_synthetic.json';put(failure,{'error':'synthetic failure'})
same('Fresh root failure blocks after warm cache','reject');failure.unlink()
other=F/'results/tune_conditional';put(other/'budget_reservations.json',[intent]);same('Other-stage unresolved affordable intent still blocks globally','reject');(other/'budget_reservations.json').unlink()
selector=F/'results/select_dynamic';put(selector/'selection_reservation.json',{'affordable':True,'reserved_work':3})
same('Selector residue still blocks through uncached reader','reject')
put(selector/'selections.json',{'only':'synthetic'});put(selector/'completion.json',{'selection_work':3,'files':{'selections.json':sha(selector/'selections.json')}})
same('Valid selector terminal receipt resolves and adds original selection cost','pass')
assert v4['all_work']()==v3['all_work']()==10
put(selector/'selections.json',{'changed':'synthetic'});same('Changed selection artifact fails despite warm training cache','reject')
put(selector/'selections.json',{'only':'synthetic'})
result={'status':'passed','checks':checks,'check_count':len(checks),'study_sha256':sha(SOURCE),'v3_sha256':sha(BASELINE),
        'script_sha256':sha(__file__),'elapsed_seconds':time.perf_counter()-started,
        'tracked_fixture_payload_bytes_read':read_bytes,'fixture_payload_bytes_written':written_bytes,
        'retained_fixture_bytes':sum(q.stat().st_size for q in F.rglob('*') if q.is_file()),
        'fixture_file_hashes':{str(q.relative_to(F)):sha(q) for q in sorted(F.rglob('*')) if q.is_file()},
        'model_calls':0,'training_calls':0,'data_decode_calls':0,'official_test_bytes_read':0,
        'cost_scope':'Read-only source/AST plus isolated synthetic JSON/raw-byte fixture operations. No model operation proxy was spent. Wall time and enumerated fixture bytes recorded; Python/OS overhead is not a complete hardware-work count.'}
(REVIEW/'EXPERIMENT_V4_CACHE_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['status','check_count','elapsed_seconds','tracked_fixture_payload_bytes_read','fixture_payload_bytes_written','retained_fixture_bytes']},indent=2))
