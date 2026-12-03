"""E21 frozen nonlearning helper fixture; never calls a production CLI mode."""
import time
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import types

def sha(raw):return hashlib.sha256(raw).hexdigest()
def check(ok,label):
    if not ok:raise AssertionError(label)
def rejected(fn,kind=RuntimeError):
    try:fn()
    except kind as exc:return type(exc).__name__+':'+str(exc)[:256]
    raise AssertionError('expected '+kind.__name__)
planpath=Path(sys.argv[1]);raw=planpath.read_bytes();check(len(raw)<=65536 and sha(raw)==sys.argv[2],'plan pin');plan=json.loads(raw)
check(Path(__file__).read_bytes() and sha(Path(__file__).read_bytes())==plan['harness']['sha256'],'harness pin')
check(dict(os.environ)==plan['environment'],'exact environment')
check(sys.executable==plan['runtime']['path'] and sys.version_info[:2]==(3,12),'runtime identity')
check(sha(Path(sys.executable).read_bytes())==plan['runtime']['sha256'],'runtime bytes')
source=Path(plan['source']['path']).read_bytes();check(sha(source)==plan['source']['sha256'],'source pin')
root=Path(plan['output_directory']);root.mkdir(mode=0o700)
module=types.ModuleType('_e21_frozen_fixture_host');module.__file__=plan['source']['path'];exec(compile(source,module.__file__,'exec'),module.__dict__)
h=module;results=[];started=time.monotonic_ns();active=None

def case(name,fn):
    value=fn();results.append({'name':name,'pass':True,'evidence':value})

def precommit():
    why=rejected(lambda:h.validate_request({},'a'*64,'b'*64))
    check(not (root/'invalid-once').exists(),'no once');return {'rejected':why,'created_child':False,'authority_test':False}

def once_failure():
    io=h.IO(time.monotonic_ns());p=root/'fake-once';own={}
    intent={'schema':'E21-fixture-intent-NOT-AUTHORITY','id':'fixture-once','consumed_fixture_only':True}
    original=h.once(io,p,intent,own)
    why=rejected(lambda:h.spawn_literal(io,plan['children']['missing'],plan['environment'],str(root)),FileNotFoundError)
    unknown=h.reap_owned(None,time.monotonic_ns()+1000000000,spawn_attempted=True)
    check(unknown['unknown_owned_residual'] and not unknown['direct_child_reaped'],'attempted failure unknown')
    h.IO(time.monotonic_ns()).publish(p/'FAILURE.json',{'failure':why,'cleanup':unknown,'fixture_only':True})
    second=rejected(lambda:h.once(h.IO(time.monotonic_ns()),p,intent,{}),FileExistsError)
    check(sha((p/'INTENT.json').read_bytes())==original,'no overwrite')
    class FailedSync(h.IO):
        def sync(self,fd):
            self.counts['fsyncs']+=1
            raise OSError('FROZEN_FIXTURE_DIRECTORY_FSYNC_FAILURE')
    partial=root/'fake-partial';why2=rejected(lambda:h.once(FailedSync(time.monotonic_ns()),partial,intent,{}),OSError)
    check(partial.is_dir() and not (partial/'INTENT.json').exists(),'partial directory retained')
    rejected(lambda:h.once(h.IO(time.monotonic_ns()),partial,intent,{}),FileExistsError)
    return {'spawn_failure':why,'second_commit':second,'partial_sync_failure':why2,'retained_partial':True,'cleanup':unknown}

def expired():
    io=h.IO(time.monotonic_ns()-2000000000,1)
    why=rejected(lambda:h.spawn_literal(io,plan['children']['missing'],plan['environment'],str(root)))
    check('absolute deadline' in why,'deadline before Popen');return {'rejected':why,'deadline_reset':False}

normal={}
def child_case(key,timeout=False):
    global active
    begin=time.monotonic_ns();io=h.IO(begin,5);progress={};failure=None;cleanup=None
    try:
        active=h.spawn_literal(io,plan['children'][key],plan['environment'],str(root))
        try:h.observe(io,active,begin+(200000000 if timeout else 3000000000),progress)
        except RuntimeError as exc:
            if not timeout:raise
            failure=h.error(exc);check('absolute deadline' in failure,'expected timeout')
    finally:
        cleanup=h.reap_owned(active,begin+4000000000,spawn_attempted=True)
        if cleanup['direct_child_reaped']:active=None
    check(cleanup['direct_child_reaped'] and not cleanup['global_clearance_claim'],'actual owned reap only')
    if timeout:check(failure is not None and cleanup['signals'] and cleanup['unknown_owned_residual'],'timeout retained unknown')
    else:
        check(not cleanup['signals'] and not cleanup['unknown_owned_residual'],'normal no signal')
        check(progress['stdout_eof'] and progress['returncode']==(7 if key=='raise' else 0),'actual code and EOF')
        if key=='normal':check(bytes.fromhex(progress['captured_hex'])==b'fixture-ok\n','literal output')
    observed=time.monotonic_ns()
    evidence={'fixture_only':True,'begin_ns':begin,'observed_after_reap_ns':observed,'failure':failure,'progress':progress,'cleanup':cleanup,'io':io.snapshot()}
    h.IO(time.monotonic_ns()).publish(root/(key+'.json'),evidence)
    if key=='normal':normal.update(evidence)
    return evidence

def traces():
    p=root/'fake-tool-trace';p.mkdir()
    begin=normal['begin_ns'];request={'cmd':'FIXTURE_ONLY_LITERAL_CHILD','workdir':str(root),'yield_time_ms':30000,'max_output_tokens':2048}
    intent={'id':'f1'*16,'request_sha256':'c'*64,'clock_domain_id':'f2'*16,'start_monotonic_ns':begin,'deadline_monotonic_ns':begin+900000000000,'request':{'tool_arguments':request}}
    observation={'id':intent['id'],'request_sha256':intent['request_sha256'],'clock_domain_id':intent['clock_domain_id'],'observed_after_S_exit_cleanup_ns':normal['observed_after_reap_ns'],'known_chain_clearance_observed':True,'failure':None}
    fake={'kind':'host','external_request_id':'FIXTURE-FAKE-PROVIDER-RESPONSE','request':request,'response':{'exit_code':0,'output':'fixture-only','wall_time_seconds':0.01,'original_token_count':1}}
    raw=(json.dumps(fake,sort_keys=True,separators=(',',':'))+'\n').encode();meta=h.retain_tool(h.IO(time.monotonic_ns()),p,0,raw,sha(raw),intent)
    rows=[(meta,fake)];good=h.evaluate_trace(intent,observation,rows);check(good['operational_outcome_pass'],'narrow trace accepted')
    checks={}
    def fails(name,r=rows,o=observation):
        try:decision=h.evaluate_trace(intent,o,r);check(not decision['operational_outcome_pass'],name);checks[name]=decision
        except RuntimeError as exc:checks[name]={'rejected':h.error(exc)}
    fails('missing-start-and-end',[])
    r=copy.deepcopy(rows);r[0][1]['response']={'session_id':314,'output':''};fails('missing-end',r)
    r=copy.deepcopy(rows);r[0][1]['request']['cmd']='MISMATCH';fails('wrong-request',r)
    r=copy.deepcopy(rows);r[0][1]['response']['original_token_count']=2049;fails('truncated',r)
    r=copy.deepcopy(rows);r[0][0]['observed_after_tool_return_ns']=begin+901000000000;fails('over-900',r)
    o=copy.deepcopy(observation);o['known_chain_clearance_observed']=False;fails('unknown-clearance',rows,o)
    o=copy.deepcopy(observation);o['observed_after_S_exit_cleanup_ns']=meta['observed_after_tool_return_ns']+1;fails('missing-post-exit-coverage',rows,o)
    r=copy.deepcopy(rows);r[0][0]['clock_domain_id']='f3'*16;fails('wrong-clock-domain',r)
    duplicate=rejected(lambda:h.retain_tool(h.IO(time.monotonic_ns()),p,0,raw,sha(raw),intent),FileExistsError)
    check((p/'TOOL_00.raw').read_bytes()==raw,'retained exact fake bytes')
    return {'scope':'Generic criterion only; fake provider envelope, real fixture child timing. No production tool receipt or authority. Metadata trusted_input text is generic and not an assertion of genuine provider provenance in this fixture.','positive':good,'negative_cases':checks,'duplicate_rejected':duplicate}

failure=None
try:
    case('invalid_precommit',precommit)
    case('once_and_partial_failures',once_failure)
    case('absolute_deadline',expired)
    case('literal_normal_child',lambda:child_case('normal'))
    case('literal_timeout_child',lambda:child_case('timeout',True))
    case('literal_bootstrap_failure',lambda:child_case('raise'))
    case('coverage_and_binding',traces)
except BaseException as exc:failure=h.error(exc)
finally:
    emergency=None
    if active is not None:emergency=h.reap_owned(active,time.monotonic_ns()+1000000000,spawn_attempted=True)
    report={'schema':'E21-nonlearning-fixture-result-v1','task':plan['task'],'plan_sha256':sys.argv[2],'source':plan['source'],'harness':plan['harness'],'fixture_only':True,'production_main_called':False,'scientific_acceptance':False,'target_executed':False,'cases':results,'failure':failure,'emergency_cleanup':emergency,'elapsed_seconds':(time.monotonic_ns()-started)/1e9,'pass':failure is None and len(results)==7}
    encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();check(len(encoded)<262144,'report bound')
    with (root/'RESULTS.json').open('xb') as f:f.write(encoded);f.flush();os.fsync(f.fileno())
    print(json.dumps({'fixture_only':True,'pass':report['pass'],'cases':len(results),'failure':failure,'result_sha256':sha(encoded)}))
sys.exit(0 if report['pass'] else 1)
