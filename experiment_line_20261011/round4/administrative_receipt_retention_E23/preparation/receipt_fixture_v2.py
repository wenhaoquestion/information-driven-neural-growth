"""E23 isolated fake provider persistence fixture. Never invokes production main/parents."""
import ast, copy, hashlib, json, os, stat, sys, types
from pathlib import Path

def need(ok,msg):
    if not ok:raise AssertionError(msg)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def encoded(o):return json.dumps(o,ensure_ascii=False,separators=(',',':')).encode('utf-8')

def main():
    need(len(sys.argv)==3,'exact fixture argv')
    planpath=Path(sys.argv[1]);plan_raw=planpath.read_bytes();need(hashlib.sha256(plan_raw).hexdigest()==sys.argv[2],'frozen plan digest')
    plan=json.loads(plan_raw);need(dict(os.environ)==plan['environment'],'exact environment')
    need(sys.version_info[:3]==tuple(plan['python_version']) and sys.platform=='darwin','fixed runtime')
    source_raw=None
    for p in plan['pins']:
        checked_raw=Path(p['path']).read_bytes();need(len(checked_raw)==p['bytes'] and hashlib.sha256(checked_raw).hexdigest()==p['sha256'],'frozen pin '+p['path'])
        if p['path']==plan['writer_path']:source_raw=checked_raw
    need(source_raw is not None,'writer pin included');src=source_raw;ast.parse(src)
    m=types.ModuleType('e23_isolated_fixture_subject');m.__file__=plan['writer_path'];exec(compile(src,m.__file__,'exec'),m.__dict__)
    root=Path(plan['output_root']);need(not root.exists(),'unique fixture run only');root.mkdir(mode=0o700)
    results=[]
    def case(name):p=root/name;p.mkdir(mode=0o700);return p
    def bundle():
        records=[]
        for i,mode in enumerate(('prepare','verify')):
            helper={'schema':'E22-three-parent-result-v1','mode':mode,'prepared_or_verified':True,'execution_admission':False,'target_consumed_by_this_step':False,'parents':[{'name':n,'device':1,'inode':11+j,'mode':448,'owner':1234} for j,n in enumerate(('outer_runs','runs','overhead'))]}
            e={'schema':'E23-trusted-coordinator-envelope-v1','observation_id':str(i+1)*32,'task':'R04-E19-CANDIDATE-INTEGRATION01','slot':'FAIR01/main/20114300/candidate/attempt01','seed':20114300,'review_task':m.REVIEW,'source_manifest_sha256':'0'*64,'parent_source_sha256':m.PARENT_SHA,'runtime_sha256':m.PYTHON_SHA,'authority_pins':{k:{'path':str(v),'sha256':'0'*64} for k,v in m.FUTURE.items()},'authority_and_history_checked':True,'complete_response_observed':True}
            response={'exit_code':0,'output':json.dumps(helper,ensure_ascii=False,separators=(',',':'))+'\n','wall_time_seconds':0.1,'chunk_id':'fixture-chunk-'+mode,'original_token_count':512,'fixture_note':"fake values only: apostrophe ' and 中文 and 😀"}
            records.append({'mode':mode,'coordinator_envelope':e,'provider':{'tool':'exec_command','request':m.parent_request(mode),'response':response}})
        return {'schema':'E23-parent-provider-pair-input-v1','records':records}
    class IO:
        def __init__(self,kind='short'):self.kind=kind;self.fsyncs=0;self.writes=0;self.reads=0;self.second_prefix=False
        def write(self,fd,data):
            self.writes+=1
            if self.kind=='zero':return 0
            if self.kind=='second' and self.fsyncs>=2:
                if self.second_prefix:raise OSError('injected second-file failure')
                self.second_prefix=True;return os.write(fd,data[:7])
            return os.write(fd,data[:17])
        def read(self,fd,n):
            self.reads+=1;b=os.read(fd,min(n,13))
            return (bytes([b[0]^1])+b[1:]) if b and self.kind=='mismatch' and self.reads==1 else b
        def fsync(self,fd):
            self.fsyncs+=1
            if self.kind=='fsync':raise OSError('injected file fsync failure')
            os.fsync(fd)
    base=bundle();raw=encoded(base);expected=m.prepare_records(raw)
    p=case('success');report=m.blank();io=IO();m.persist(str(p),raw,report,io)
    need(report['pair_persisted'] and io.fsyncs==4 and len(report['files'])==2,'full success')
    need(set(x.name for x in p.iterdir())==set(m.FILES),'exact two names')
    for n,data,row in zip(m.FILES,expected,base['records']):
        q=p/n;need(q.read_bytes()==data and stat.S_IMODE(q.stat().st_mode)==0o600,'complete canonical bytes/mode')
        got=json.loads(data);need(got['provider_object_representation']==row['provider'],'all provider fields preserved')
    results.append({'group':'success_short_IO_and_exact_provider_fields','pass':True,'write_calls':io.writes,'read_calls':io.reads,'fsync_calls':io.fsyncs})
    def fail(name,data,kind=None):
        p=case(name);rep=m.blank();io=IO(kind or 'short')
        try:m.persist(str(p),data,rep,io)
        except (ValueError,OSError,UnicodeError) as exc:reason=type(exc).__name__+':'+str(exc)[:160]
        else:raise AssertionError('expected rejection '+name)
        need(rep['pair_persisted'] is False,'failure cannot report success');return p,rep,reason
    p,rep,reason=fail('second_partial',raw,'second')
    need((p/m.FILES[0]).read_bytes()==expected[0] and (p/m.FILES[1]).read_bytes()==expected[1][:7] and len(rep['files'])==1,'first full plus second partial retained')
    results.append({'group':'second_file_failure_prefix_retained','pass':True,'reason':reason})
    cases=[]
    for kind in ('zero','fsync','mismatch'):
        p,rep,reason=fail('failure_'+kind,raw,kind);need(set(x.name for x in p.iterdir())=={m.FILES[0]},'no second file on early failure')
        need((p/m.FILES[0]).read_bytes()==(b'' if kind=='zero' else expected[0]),'same-name retained prefix')
        cases.append({'case':kind,'reason':reason})
    results.append({'group':'zero_write_fsync_readback_failure','pass':True,'cases':cases})
    cases=[]
    for kind in ('existing','dangling'):
        p=case(kind);q=p/m.FILES[1]
        if kind=='existing':q.write_bytes(b'old-partial')
        else:q.symlink_to('missing-fixture-target')
        before=q.lstat();rep=m.blank()
        try:m.persist(str(p),raw,rep,IO())
        except ValueError:pass
        else:raise AssertionError('existing object accepted')
        need(not rep['pair_persisted'] and not (p/m.FILES[0]).exists() and q.lstat().st_ino==before.st_ino,'exclusive refusal before writes')
        need((q.read_bytes()==b'old-partial') if kind=='existing' else os.readlink(q)=='missing-fixture-target','object preserved')
        cases.append(kind)
    results.append({'group':'existing_regular_and_dangling_refused','pass':True,'cases':cases})
    cases=[]
    for kind in ('raw','ascii_record','nonBMP_record'):
        b=copy.deepcopy(base)
        if kind=='raw':data=b'x'*(m.INPUT_CAP+1)
        elif kind=='ascii_record':b['records'][0]['provider']['response']['extra']=['x'*16000]*4;data=encoded(b)
        else:b['records'][0]['provider']['response']['extra']='😀'*6000;data=encoded(b)
        if kind!='raw':need(len(data)<=m.INPUT_CAP,'valid-size input tests serialization expansion')
        p,rep,reason=fail('oversize_'+kind,data);need(not list(p.iterdir()),'oversize rejects before filesystem publication')
        cases.append({'case':kind,'input_bytes':len(data),'reason':reason})
    results.append({'group':'input_and_ASCII_nonBMP_encoding_caps','pass':True,'cases':cases})
    cases=[]
    for kind in ('parents','failed_provider','truncated_output','contradictory_helper'):
        b=copy.deepcopy(base);r=b['records'][1]['provider']['response']
        if kind=='failed_provider':r['exit_code']=125
        elif kind=='truncated_output':r['output']=r['output'][:-8]
        else:
            h=json.loads(r['output'])
            if kind=='parents':h['parents'][2]['inode']=999
            else:h['failure']='injected contradictory helper'
            r['output']=json.dumps(h)+'\n'
        p,rep,reason=fail('invalid_'+kind,encoded(b));need(not list(p.iterdir()),'invalid successful-pair input before persistence')
        cases.append({'case':kind,'reason':reason})
    results.append({'group':'identity_and_provider_helper_failure_rejection','pass':True,'cases':cases})
    need(len(results)==6 and all(x['pass'] for x in results),'six groups')
    files=[p for p in root.rglob('*') if p.is_file() and not p.is_symlink()];size=sum(p.stat().st_size for p in files)
    need(size+131072<=4194304,'fixture output budget including result reserve')
    result={'schema':'E23-isolated-fake-fixture-result-v1','fake_only':True,'actual_provider_provenance_tested':False,'main_or_parent_helper_invoked':False,'target_invocations':0,'groups':results,'groups_passed':6,'output_bytes_before_report':size,'plan_sha256':sys.argv[2],'writer_sha256':hashlib.sha256(source_raw).hexdigest(),'raw_input_bytes':len(raw),'raw_input_sha256':hashlib.sha256(raw).hexdigest(),'expected_record_bytes':[len(x) for x in expected]}
    data=json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True).encode()+b'\n';need(len(data)<=131072,'report cap')
    with (root/'RESULTS.json').open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    print(json.dumps({'groups_passed':6,'fake_only':True,'output_bytes':size+len(data),'results':str(root/'RESULTS.json')},sort_keys=True))

if __name__=='__main__':main()
