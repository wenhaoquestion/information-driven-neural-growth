"""One finite trusted coordinator journal / stdlib supervisor boundary.
No command is authorized by this source. Production paths are fixed; fixtures
may call generic helpers only, with their own paths and literal children.
The coordinator retains the actual tool transcript; absent history is UNKNOWN.
"""
import time
BOOT_NS=time.monotonic_ns()
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import select
import shlex
import signal
import stat
import subprocess
import sys
import types

BASE=Path(__file__).absolute().parent
COORD=BASE.parent/'real_fair_execution_v2/coordination'
ROOT=COORD/'CANDIDATE_20114300_HOST_ONCE'
INPUTS=BASE/'host_inputs'
TASK='R04-E19-CANDIDATE-INTEGRATION01'
SLOT='FAIR01/main/20114300/candidate/attempt01'
ENV={'LC_ALL':'C','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','OMP_NUM_THREADS':'1',
     'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','VECLIB_MAXIMUM_THREADS':'1',
     '__CF_USER_TEXT_ENCODING':'0x1F5:0x0:0x0'}
NS=1000000000
RECORD_CAP=65536
TOOL_CAP=262144
TOOL_COUNT=40
READ_CALLS=256
WRITE_CALLS=16
POLL_CAP=32768
CAPTURE_CAP=16384


def need(ok,msg):
    if not ok:raise RuntimeError(msg)


def digest(raw):return hashlib.sha256(raw).hexdigest()


def error(exc):
    args=BaseException.args.__get__(exc,type(exc))
    return type(exc).__name__[:96]+(':'+args[0][:512] if args and type(args[0]) is str else '')


def parse(raw):
    def pairs(items):
        out={}
        for k,v in items:need(k not in out,'duplicate key');out[k]=v
        return out
    value=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite')))
    need(type(value) is dict,'object required');return value


def record_bytes(value):
    left=[2048];encoded_upper=[1]
    def quoted_bytes(x):return 2+sum(2 if c in (chr(34),chr(92)) else 6 if ord(c)<32 else len(c.encode()) for c in x)
    def visit(x,depth):
        left[0]-=1;need(left[0]>=0 and depth<=10,'record shape')
        if type(x) is dict:
            need(len(x)<=64,'record members');encoded_upper[0]+=2
            for k,v in x.items():
                need(type(k) is str and len(k.encode())<=128,'record key')
                encoded_upper[0]+=quoted_bytes(k)+2;visit(v,depth+1)
        elif type(x) is list:
            need(len(x)<=128,'record items');encoded_upper[0]+=2
            for v in x:encoded_upper[0]+=1;visit(v,depth+1)
        elif type(x) is str:
            need(len(x.encode())<=4096,'record string');encoded_upper[0]+=quoted_bytes(x)
        elif type(x) is int:
            need(abs(x)<2**127,'record integer');encoded_upper[0]+=41
        elif type(x) is float:
            need(math.isfinite(x),'record finite float');encoded_upper[0]+=129
        else:need(x is None or type(x) is bool,'record scalar');encoded_upper[0]+=5
        need(encoded_upper[0]<=RECORD_CAP,'pre-encoding byte upper bound')
    visit(value,0)
    raw=(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()
    need(len(raw)<=RECORD_CAP,'record encoded bytes');return raw


class IO:
    def __init__(self,start_ns,seconds=30):
        need(type(start_ns) is int and start_ns>0 and type(seconds) is int and 0<seconds<=900,'clock')
        self.start_ns=start_ns;self.deadline_ns=start_ns+seconds*NS
        self.counts=dict(reads=0,read_bytes=0,hash_bytes=0,parses=0,writes=0,write_bytes=0,fsyncs=0,
                         pipe_reads=0,pipe_bytes=0,polls=0,serialized_bytes=0,record_attempts=0,stdin_calls=0,stdin_bytes=0,parse_bytes=0,encoding_attempts=0,encoding_upper_bytes=0,decode_bytes=0)
        self.unknown=dict(read_bytes=False,write_bytes=False,pipe_bytes=False,stdin_bytes=False,serialization=False)
    def check(self,cutoff=None):
        need(time.monotonic_ns()<min(self.deadline_ns,cutoff or self.deadline_ns),'absolute deadline')
    def read(self,path,cap,expected=None):
        self.check();self.counts['reads']+=1;need(self.counts['reads']<=READ_CALLS,'read calls')
        p=Path(path);need(p.is_absolute() and '..' not in p.parts and len(str(p).encode())<=4096,'path')
        need(type(cap) is int and 0<cap<=2097152,'read cap')
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size<=cap,'read file')
            try:
                with os.fdopen(fd,'rb',closefd=False) as f:raw=f.read(cap+1)
            except BaseException:self.unknown['read_bytes']=True;raise
            self.counts['read_bytes']+=len(raw)
            after=os.fstat(fd);key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            need(len(raw)<=cap and len(raw)==before.st_size and key(before)==key(after),'changed read')
        finally:os.close(fd)
        actual=self.hash(raw)
        need(expected is None or expected==actual,'input hash');self.check();return raw
    def obj(self,path,cap=RECORD_CAP,expected=None):
        raw=self.read(path,cap,expected);return self.parse(raw),raw
    def hash(self,raw):
        self.counts['hash_bytes']+=len(raw);return digest(raw)
    def parse(self,raw):
        self.counts['parses']+=1;self.counts['parse_bytes']+=len(raw);return parse(raw)
    def encode(self,value,input_bound,newline=False):
        need(type(input_bound) is int and 0<=input_bound<=2097152,'encoding input bound')
        upper=6*input_bound+4096
        self.counts['encoding_attempts']+=1;self.counts['encoding_upper_bytes']+=upper
        try:raw=(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+('\n' if newline else '')).encode()
        except BaseException:self.unknown['serialization']=True;raise
        self.counts['serialized_bytes']+=len(raw);need(len(raw)<=upper,'encoding upper');return raw
    def stdin(self,cap,expected):
        self.check();self.counts['stdin_calls']+=1;need(self.counts['stdin_calls']==1 and 0<cap<=2097152,'stdin cap')
        try:raw=sys.stdin.buffer.read(cap+1)
        except BaseException:self.unknown['stdin_bytes']=True;raise
        self.counts['stdin_bytes']+=len(raw);need(len(raw)<=cap and self.hash(raw)==expected,'stdin bytes/hash');self.check();return raw
    def sync(self,fd):
        self.check();self.counts['fsyncs']+=1;os.fsync(fd);self.check()
    def raw_once(self,path,raw,cap=RECORD_CAP):
        self.check();self.counts['writes']+=1;need(self.counts['writes']<=WRITE_CALLS,'write calls')
        need(type(raw) is bytes and len(raw)<=cap and cap<=2097152,'write bytes')
        p=Path(path);fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        try:
            try:n=os.write(fd,raw)
            except BaseException:self.unknown['write_bytes']=True;raise
            self.counts['write_bytes']+=max(n,0);need(n==len(raw),'short write retained');self.sync(fd)
        finally:os.close(fd)
        fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:self.sync(fd)
        finally:os.close(fd)
        expected=self.hash(raw)
        need(self.read(p,cap,expected)==raw,'readback');return expected
    def publish(self,path,value):
        self.counts['record_attempts']+=1
        try:raw=record_bytes(value)
        except BaseException:self.unknown['serialization']=True;raise
        self.counts['serialized_bytes']+=len(raw);return self.raw_once(path,raw)
    def snapshot(self):return {'counts':dict(self.counts),'unknown':dict(self.unknown),'scope':'checkpoint; final publication/exit accounted externally'}


def once(io,root,intent,ownership):
    """No delete/retry path, including empty directory after failed fsync/write."""
    io.check();os.mkdir(root,0o700);st=root.lstat();ownership.update(device=st.st_dev,inode=st.st_ino)
    fd=os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:io.sync(fd)
    finally:os.close(fd)
    return io.publish(root/'INTENT.json',intent)


def own_directory(root,ownership):
    if not ownership:return False
    st=root.lstat();return stat.S_ISDIR(st.st_mode) and (st.st_dev,st.st_ino)==(ownership['device'],ownership['inode'])


def spawn_literal(io,argv,environment,cwd,pass_fds=()):
    io.check();need(type(argv) is list and 1<=len(argv)<=64 and all(type(v) is str and len(v.encode())<=4096 for v in argv),'argv')
    need(type(environment) is dict and len(environment)<=16,'env count')
    for k,v in environment.items():need(type(k) is str and len(k)<=128 and type(v) is str and len(v)<=4096,'env value')
    need(type(cwd) is str and len(cwd.encode())<=4096,'cwd')
    return subprocess.Popen(argv,env=environment,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                            close_fds=True,pass_fds=pass_fds,start_new_session=True)


def observe(io,proc,cutoff_ns,progress,live=None):
    need(proc.stdout is not None,'owned stdout');fd=proc.stdout.fileno();os.set_blocking(fd,False);captured=bytearray()
    try:
        for _ in range(POLL_CAP):
            io.check(cutoff_ns);io.counts['polls']+=1
            if live is not None:live()
            ready,_,_=select.select([fd],[],[],min(.05,max(0,(cutoff_ns-time.monotonic_ns())/NS)))
            if ready:
                io.counts['pipe_reads']+=1
                try:part=os.read(fd,4096)
                except BaseException:io.unknown['pipe_bytes']=True;raise
                io.counts['pipe_bytes']+=len(part)
                need(len(captured)+len(part)<=CAPTURE_CAP,'capture byte limit');captured.extend(part)
                if not part:progress['stdout_eof']=True
            rc=proc.poll()
            if rc is not None:
                progress.update(returncode=rc,child_exit_observed_ns=time.monotonic_ns())
                for _drain in range(6):
                    if progress.get('stdout_eof'):break
                    ready,_,_=select.select([fd],[],[],0)
                    if not ready:break
                    io.counts['pipe_reads']+=1
                    try:part=os.read(fd,4096)
                    except BaseException:io.unknown['pipe_bytes']=True;raise
                    io.counts['pipe_bytes']+=len(part)
                    need(len(captured)+len(part)<=CAPTURE_CAP,'capture byte limit');captured.extend(part)
                    if not part:progress['stdout_eof']=True
                need(progress.get('stdout_eof') is True,'owned stdout EOF not observed')
                return
        raise RuntimeError('poll ceiling')
    finally:
        progress['captured_hex']=captured.hex();proc.stdout.close()


def reap_owned(proc,deadline_ns,spawn_attempted=False):
    out={'direct_child_reaped':False,'signals':[],'unknown_owned_residual':False,'global_clearance_claim':False}
    if proc is None:return dict(out,no_child_created=not spawn_attempted,direct_child_reaped=not spawn_attempted,unknown_owned_residual=spawn_attempted,spawn_attempted=spawn_attempted)
    try:
        if proc.returncode is None:
            try:proc.wait(timeout=0)
            except subprocess.TimeoutExpired:pass
        if proc.returncode is None:
            os.killpg(proc.pid,signal.SIGTERM);out['signals'].append('TERM')
            try:proc.wait(timeout=max(0,min(.2,(deadline_ns-time.monotonic_ns())/NS)))
            except subprocess.TimeoutExpired:pass
        if proc.returncode is None:
            os.killpg(proc.pid,signal.SIGKILL);out['signals'].append('KILL')
            try:proc.wait(timeout=max(0,(deadline_ns-time.monotonic_ns())/NS))
            except subprocess.TimeoutExpired:pass
        out.update(direct_child_reaped=proc.returncode is not None,returncode=proc.returncode,
                   unknown_owned_residual=proc.returncode is None or bool(out['signals']))
    except BaseException as exc:out.update(error=error(exc),unknown_owned_residual=True)
    return out


def checked_entry(io,expected):
    need(len(expected)==64 and all(c in '0123456789abcdef' for c in expected),'entry sha')
    path=BASE/'entry_dispatch.py';raw=io.read(path,2097152,expected)
    module=types.ModuleType('_e21_verified_entry');module.__file__=str(path)
    exec(compile(raw,str(path),'exec'),module.__dict__)
    return module


def host_argv(launch_id,grant_sha,entry_sha):
    return ['/usr/bin/env','-i',*[k+'='+v for k,v in sorted(ENV.items())],sys.executable,'-I','-S','-B',str(BASE/'host_boundary.py'),'run',launch_id,grant_sha,entry_sha]


def validate_request(request,grant_sha,entry_sha):
    keys={'schema','id','clock_domain_id','task','slot','seed','argv','environment','cwd','tool','tool_arguments'}
    need(set(request)==keys and request['schema']=='E21-host-tool-request-v1','request schema')
    for k in ('id','clock_domain_id'):need(type(request[k]) is str and len(request[k])==32 and all(c in '0123456789abcdef' for c in request[k]),'request identity')
    argv=host_argv(request['id'],grant_sha,entry_sha)
    expected={'cmd':shlex.join(argv),'workdir':str(BASE),'yield_time_ms':30000,'max_output_tokens':2048}
    need(request['task']==TASK and request['slot']==SLOT and type(request['seed']) is int and request['seed']==20114300,'request slot')
    need(request['argv']==argv and request['environment']==ENV and request['cwd']==str(BASE) and request['tool']=='exec_command' and request['tool_arguments']==expected,'exact host tool request')
    return request


def commit(grant_sha,entry_sha,request_sha):
    io=IO(BOOT_NS,900);entry=checked_entry(io,entry_sha);eb=entry.Budget(BOOT_NS)
    request,request_raw=io.obj(INPUTS/'REQUEST.json',RECORD_CAP,request_sha);validate_request(request,grant_sha,entry_sha)
    bundle=entry.authority(eb,grant_sha);need(bundle['spec']['source_files'].get(str(BASE/'host_boundary.py'))==io.hash(io.read(BASE/'host_boundary.py',2097152)),'reviewed host source')
    locks=entry.hold_locks(eb);ownership={}
    try:
        need(entry.authority(eb,grant_sha)==bundle,'post-lock authority change')
        need(not ROOT.exists() and not entry.ONCE.exists() and not entry.ACTIVE.exists(),'prior commitment requires HOLD')
        intent={'schema':'E21-host-intent-v1','id':request['id'],'task':TASK,'slot':SLOT,'seed':20114300,
                'original_slot_entered_no_retry':True,'start_monotonic_ns':BOOT_NS,'deadline_monotonic_ns':BOOT_NS+900*NS,
                'clock_domain_id':request['clock_domain_id'],'admission_sha256':grant_sha,'entry_source_sha256':entry_sha,
                'host_source_sha256':bundle['spec']['source_files'][str(BASE/'host_boundary.py')],
                'request_sha256':request_sha,'request':request,'approval_pins':bundle['pins'],
                'runtime':bundle['spec']['runtime'],'authority_checkpoint':eb.snapshot(),'journal_checkpoint':io.snapshot(),
                'trusted_history':'Coordinator checked persistent tool/launch history; local absence alone never permits another commit.',
                'bootstrap_scope':'Journal interpreter/imports before BOOT_NS are administrative preparation; native cost unknown, raw commit tool receipt retained separately.'}
        intent_sha=once(io,ROOT,intent,ownership)
        print(json.dumps({'intent_sha256':intent_sha,'id':request['id'],'consumed':True,'host_not_started':True}))
        return 0
    except BaseException as exc:
        if own_directory(ROOT,ownership):
            try:io.publish(ROOT/'COMMIT_FAILURE.json',{'failure':error(exc),'original_slot_entered_no_retry':True,'checkpoint':io.snapshot()})
            except BaseException:pass
        raise
    finally:
        for fd in reversed(locks):os.close(fd)


def read_intent(io,launch_id=None):
    st=ROOT.lstat();need(stat.S_ISDIR(st.st_mode),'journal root')
    intent,raw=io.obj(ROOT/'INTENT.json')
    need(intent.get('schema')=='E21-host-intent-v1' and intent.get('task')==TASK and intent.get('slot')==SLOT and intent.get('original_slot_entered_no_retry') is True,'intent identity')
    need(launch_id is None or intent.get('id')==launch_id,'intent ID')
    need(type(intent.get('start_monotonic_ns')) is int and intent['deadline_monotonic_ns']==intent['start_monotonic_ns']+900*NS,'intent deadline')
    return intent,io.hash(raw)


def run_host(launch_id,grant_sha,entry_sha):
    preliminary=IO(BOOT_NS,30);intent,intent_sha=read_intent(preliminary,launch_id)
    need(intent['admission_sha256']==grant_sha and intent['entry_source_sha256']==entry_sha,'host CLI binding')
    io=IO(intent['start_monotonic_ns'],900);io.check();need(intent['start_monotonic_ns']<=BOOT_NS,'host clock continuity')
    io.publish(ROOT/'HOST_STARTED',{'schema':'E21-host-started-v1','id':launch_id,'host_pid':os.getpid(),'intent_sha256':intent_sha})
    proc=None;fds=[];progress={};failure=None;entry=None;eb=None;chain=False;spawn_attempted=False
    previous={s:signal.signal(s,lambda n,f:(_ for _ in ()).throw(InterruptedError('host signal'))) for s in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP)}
    try:
        need(io.hash(io.read(BASE/'host_boundary.py',2097152))==intent['host_source_sha256'],'host source binding')
        validate_request(intent['request'],grant_sha,entry_sha)
        entry=checked_entry(io,entry_sha);eb=entry.Budget(intent['start_monotonic_ns']);bundle=entry.authority(eb,grant_sha)
        need(bundle['pins']==intent['approval_pins'],'host authority identity')
        rfd,wfd=os.pipe();fds=[rfd,wfd]
        argv=[sys.executable,'-I','-S','-B',str(BASE/'entry_dispatch.py'),'--schedule',grant_sha,launch_id,str(rfd)]
        io.check(io.start_ns+840*NS);spawn_attempted=True;proc=spawn_literal(io,argv,ENV,str(BASE),(rfd,));os.close(rfd);fds.remove(rfd)
        handoff={'schema':'E21-host-handoff-v1','id':launch_id,'host_pid':os.getpid(),'scheduler_pid':proc.pid,
                 'intent_sha256':intent_sha,'admission_sha256':grant_sha,'entry_source_sha256':entry_sha,
                 'start_monotonic_ns':io.start_ns,'deadline_monotonic_ns':io.deadline_ns}
        hs=io.publish(ROOT/'HANDOFF.json',handoff);need(os.write(wfd,hs.encode())==64,'host pipe short write');os.close(wfd);fds.remove(wfd)
        observe(io,proc,io.start_ns+898*NS,progress,lambda:entry.live(eb))
        saved,raw=io.obj(entry.ONCE/'HOST_TERMINAL.json')
        need(saved.get('host_launch_id')==launch_id and saved.get('host_intent_sha256')==intent_sha and saved.get('host_parent_pid')==os.getpid(),'scheduler terminal binding')
        d,dr=io.obj(entry.ONCE/'DISPATCH_TERMINAL.json')
        need(d.get('id')==saved.get('id') and io.hash(dr)==saved.get('result',{}).get('dispatch_terminal_sha256'),'dispatch terminal pin')
        chain=(saved.get('failure') is None and saved.get('child',{}).get('direct_child_reaped') is True and
               saved.get('result',{}).get('returncode')==0 and d.get('failure') is None and
               d.get('child',{}).get('direct_child_reaped') is True and d.get('result',{}).get('returncode')==0 and
               d.get('result',{}).get('outer_session_clearance_observed') is True)
        progress['scheduler_terminal_sha256']=io.hash(raw);progress['dispatch_terminal_sha256']=io.hash(dr)
    except BaseException as exc:failure=error(exc)
    finally:
        for fd in fds:
            try:os.close(fd)
            except OSError:pass
        child=reap_owned(proc,io.start_ns+899*NS,spawn_attempted)
        result={'schema':'E21-host-observation-v1','id':launch_id,'task':TASK,'slot':SLOT,'intent_sha256':intent_sha,
                'request_sha256':intent['request_sha256'],'clock_domain_id':intent['clock_domain_id'],
                'start_monotonic_ns':io.start_ns,'deadline_monotonic_ns':io.deadline_ns,'observed_after_S_exit_cleanup_ns':time.monotonic_ns(),
                'failure':failure,'child':child,'spawn_attempted':spawn_attempted,'result':{k:v for k,v in progress.items() if k!='captured_hex'},
                'known_chain_clearance_observed':chain and child['direct_child_reaped'] and not child['unknown_owned_residual'],
                'global_session_clearance_claim':False,'historical_unknown_acknowledged':True,
                'measurement_scope':'Through S exit/reap and final readbacks. H final publication/exit requires retained actual external tool response.',
                'journal_checkpoint':io.snapshot(),'preliminary_checkpoint':preliminary.snapshot(),'authority_checkpoint':None if eb is None else eb.snapshot(),
                'scientific_acceptance':False}
        try:
            capture=progress.get('captured_hex','')
            if capture:io.publish(ROOT/'CAPTURE.json',{'hex_chunks':[capture[i:i+4096] for i in range(0,len(capture),4096)]})
            io.publish(ROOT/'OBSERVATION.json',result)
        except BaseException as exc:failure='host publication uncertain:'+error(exc);print(failure,file=sys.stderr)
        for sig,handler in previous.items():signal.signal(sig,handler)
    return 0 if failure is None and progress.get('returncode')==0 and result['known_chain_clearance_observed'] else 125


def retain_tool(io,root,index,raw,expected,intent):
    need(type(index) is int and 0<=index<TOOL_COUNT and len(raw)<=TOOL_CAP and io.hash(raw)==expected,'tool raw bounds/hash')
    value=io.parse(raw);need(set(value)=={'kind','external_request_id','request','response'},'raw tool envelope')
    need(value['kind'] in ('host','host_poll','commit','administrative'),'tool kind')
    need(type(value['external_request_id']) is str and 1<=len(value['external_request_id'])<=256,'external request ID')
    need(type(value['request']) is dict and type(value['response']) is dict,'actual request/response objects')
    need(intent['start_monotonic_ns']<=time.monotonic_ns(),'retention clock continuity')
    # Raw bytes first; partial raw or metadata files permanently consume this index.
    raw_sha=io.raw_once(root/('TOOL_%02d.raw'%index),raw,TOOL_CAP)
    metadata={'schema':'E21-retained-tool-v1','id':intent['id'],'index':index,'kind':value['kind'],
              'raw_sha256':raw_sha,'request_sha256':intent['request_sha256'],'clock_domain_id':intent['clock_domain_id'],
              'observed_after_tool_return_ns':time.monotonic_ns(),'external_request_id':value['external_request_id'],
              'trusted_input':'Exact real tool request/response copied by coordinator; content is not synthesized by this tool.',
              'outside_measured_interval':'This metadata publication and retain-tool exit are separate administrative closure costs.'}
    io.publish(root/('TOOL_%02d.json'%index),metadata);return metadata


def evaluate_trace(intent,observation,rows):
    """Pure bounded interpreter of actual retained tool events, also fixture tested."""
    need(type(rows) is list and 0<=len(rows)<=TOOL_COUNT,'tool event count')
    session=None;started=False;closed=False;last_ns=None;previous_stamp=None;code=None;unknown=[]
    for metadata,raw in rows:
        need(metadata['id']==intent['id'] and metadata['request_sha256']==intent['request_sha256'] and metadata['clock_domain_id']==intent['clock_domain_id'],'trace identity')
        stamp=metadata['observed_after_tool_return_ns'];need(type(stamp) is int and stamp>=intent['start_monotonic_ns'] and (previous_stamp is None or stamp>=previous_stamp),'trace monotonic order')
        previous_stamp=stamp
        need(metadata['kind']==raw['kind'] and metadata['external_request_id']==raw['external_request_id'],'trace raw metadata identity')
        if raw['kind'] not in ('host','host_poll'):continue
        need(not closed,'events after closed host call')
        req=raw['request'];response=raw['response']
        if type(response.get('original_token_count')) is int and response['original_token_count']>2048:unknown.append('tool output truncation indicated')
        if raw['kind']=='host':
            need(not started and req==intent['request']['tool_arguments'],'exact one physical host request');started=True
        else:
            need(started and session is not None and set(req)=={'session_id','chars','yield_time_ms','max_output_tokens'} and req['session_id']==session and req['chars']=='' and req['yield_time_ms']==30000 and req['max_output_tokens']==2048,'exact host poll')
        if type(response.get('exit_code')) is int:
            need(response.get('session_id') is None,'exit/session ambiguity');closed=True;code=response['exit_code']
        elif type(response.get('session_id')) is int:
            need(session is None or session==response['session_id'],'changed tool session');session=response['session_id']
        else:unknown.append('missing tool completion or session identity')
        last_ns=stamp
    need(observation['id']==intent['id'] and observation['request_sha256']==intent['request_sha256'] and observation['clock_domain_id']==intent['clock_domain_id'],'observation identity')
    observed=observation['observed_after_S_exit_cleanup_ns']
    covered=started and closed and last_ns is not None and last_ns>=observed>=intent['start_monotonic_ns'] and not unknown
    elapsed=None if not covered else (last_ns-intent['start_monotonic_ns'])/NS
    within=covered and last_ns<=intent['deadline_monotonic_ns']
    clear=observation.get('known_chain_clearance_observed') is True and observation.get('failure') is None
    return {'complete_target_interval_covered':covered,'whole_observed_elapsed_seconds':elapsed,
            'within_900_seconds':bool(within),'tool_exit_code':code,'known_chain_clearance_observed':clear,
            'operational_outcome_pass':bool(within and clear and code==0),
            'state':'observed_operational_completion' if within and clear and code==0 else 'failed_or_uncertain_consumed',
            'unknown_reasons':unknown,'original_slot_entered_no_retry':True,'scientific_acceptance':False,
            'administrative_tail':'Retain metadata/exit and this seal publication/exit are separate charged closure. No claim they are inside this measured target interval.'}


def tool_command(io,argv,raw):
    """Canonical safe quoted-heredoc request. Raw input is one JSON line."""
    need(type(raw) is bytes and len(raw)<=2097152,'tool stdin bytes')
    value=io.parse(raw);canonical=io.encode(value,len(raw),newline=True)
    need(raw==canonical,'exact canonical tool input')
    delimiter='E21_FROZEN_JSON_INPUT'
    io.counts['decode_bytes']+=len(raw);decoded=raw.decode();need(delimiter not in decoded.splitlines(),'heredoc delimiter')
    return {'cmd':shlex.join(argv)+" <<'"+delimiter+"'\n"+raw.decode()+delimiter,
            'workdir':str(BASE),'yield_time_ms':30000,'max_output_tokens':2048}


def stage(grant_sha,entry_sha,request_sha):
    # Inert request preparation; no physical slot is consumed or approved here.
    io=IO(BOOT_NS);raw=io.stdin(RECORD_CAP,request_sha);request=io.parse(raw);validate_request(request,grant_sha,entry_sha)
    if not INPUTS.exists():
        INPUTS.mkdir(mode=0o700)
        fd=os.open(BASE,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:io.sync(fd)
        finally:os.close(fd)
    need(stat.S_ISDIR(INPUTS.lstat().st_mode),'input directory')
    io.raw_once(INPUTS/'REQUEST.json',raw)
    print(json.dumps({'staged_request_sha256':request_sha,'execution_admission':False}));return 0


def retain(index,raw_sha):
    io=IO(BOOT_NS);intent,_=read_intent(io);need(type(index) is int and 0<=index<TOOL_COUNT,'retention index')
    raw=io.stdin(TOOL_CAP,raw_sha)
    # The input and retained copy are both counted. Any partial input consumes its index.
    io.raw_once(INPUTS/('TOOL_%02d.json'%index),raw,TOOL_CAP)
    meta=retain_tool(io,ROOT,index,raw,raw_sha,intent)
    print(json.dumps({'retained_index':index,'raw_sha256':raw_sha,'observed_after_tool_return_ns':meta['observed_after_tool_return_ns']}));return 0


def checked_external_receipts(io,intent,rows,receipt_bundle):
    # Actual external objects are trusted coordinator inputs, never manufactured here.
    need(set(receipt_bundle)=={'schema','id','clock_domain_id','stage_receipt','commit_receipt','retention_receipts'},'external receipt bundle schema')
    need(receipt_bundle['schema']=='E21-real-external-receipts-v1' and receipt_bundle['id']==intent['id'] and receipt_bundle['clock_domain_id']==intent['clock_domain_id'],'external receipt bundle identity')
    def measured(response,successful=False):
        need(type(response) is dict,'external response')
        if successful:need(type(response.get('exit_code')) is int and response['exit_code']==0 and response.get('session_id') is None,'external call not conclusively successful')
        need(type(response.get('output')) is str and len(response['output'].encode())<=16384,'external output bound')
        elapsed=response.get('wall_time_seconds');need(type(elapsed) in (int,float) and not isinstance(elapsed,bool) and math.isfinite(elapsed) and elapsed>=0,'actual external elapsed missing')
        need(type(response.get('original_token_count',0)) is int and 0<=response.get('original_token_count',0)<=2048,'external truncation')
        return {'tool_elapsed_seconds':elapsed,'conservative_charge_seconds':math.ceil(elapsed)+1}
    prefix=['/usr/bin/env','-i',*[k+'='+v for k,v in sorted(ENV.items())],sys.executable,'-I','-S','-B',str(BASE/'host_boundary.py')]
    request_raw=io.read(INPUTS/'REQUEST.json',RECORD_CAP,intent['request_sha256'])
    args=[intent['admission_sha256'],intent['entry_source_sha256'],intent['request_sha256']]
    expected_stage=tool_command(io,prefix+['stage']+args,request_raw)
    expected_commit={'cmd':shlex.join(prefix+['commit']+args),'workdir':str(BASE),'yield_time_ms':30000,'max_output_tokens':2048}
    seen=set()
    def binding(item,expected,extra=()):
        need(type(item) is dict and set(item)=={'external_request_id','command_sha256','response',*extra},'external receipt schema')
        rid=item['external_request_id'];need(type(rid) is str and 1<=len(rid)<=256 and rid not in seen,'unique external request ID');seen.add(rid)
        encoded=io.encode(expected,len(expected['cmd'].encode())+4096)
        need(item['command_sha256']==io.hash(encoded),'exact external request binding')
        return measured(item['response'],True)
    stage_cost=binding(receipt_bundle['stage_receipt'],expected_stage)
    staged=io.parse(receipt_bundle['stage_receipt']['response']['output'].encode())
    need(staged=={'staged_request_sha256':intent['request_sha256'],'execution_admission':False},'stage outcome binding')
    commit_cost=binding(receipt_bundle['commit_receipt'],expected_commit)
    committed=io.parse(receipt_bundle['commit_receipt']['response']['output'].encode())
    need(committed.get('id')==intent['id'] and committed.get('consumed') is True and committed.get('host_not_started') is True,'actual commit outcome')
    intent_raw=io.read(ROOT/'INTENT.json',RECORD_CAP)
    need(committed.get('intent_sha256')==io.hash(intent_raw),'commit intent hash')
    entries=receipt_bundle['retention_receipts'];need(type(entries) is list and len(entries)==len(rows)<=TOOL_COUNT,'exact retention outcomes count')
    actual=[];host_costs=[];raw_ids=set()
    for item,(meta,raw_value) in zip(entries,rows):
        need(item.get('index')==meta['index'],'retention index')
        raw=io.read(ROOT/('TOOL_%02d.raw'%meta['index']),TOOL_CAP,meta['raw_sha256'])
        argv=prefix+['retain',str(meta['index']),meta['raw_sha256']]
        cost=binding(item,tool_command(io,argv,raw),('index',))
        saved=io.parse(item['response']['output'].encode())
        need(saved=={'retained_index':meta['index'],'raw_sha256':meta['raw_sha256'],'observed_after_tool_return_ns':meta['observed_after_tool_return_ns']},'retention machine outcome binding')
        actual.append(dict(cost,index=meta['index']))
        # Only host and host_poll are needed: stage/commit/retainer outcomes above
        # carry their own exact requests. No hidden extra administrative calls.
        need(raw_value['kind'] in ('host','host_poll'),'production trace kind')
        rid=raw_value['external_request_id'];need(rid not in seen and rid not in raw_ids,'unique host event request ID');raw_ids.add(rid)
        host_costs.append(dict(measured(raw_value['response']),index=meta['index']))
    need(not (raw_ids & seen),'external request ID collision')
    costs=[stage_cost,commit_cost,*actual,*host_costs]
    return {'stage':stage_cost,'commit':commit_cost,'retention_calls':actual,'host_tool_events':host_costs,
            'known_conservative_charge_seconds':sum(x['conservative_charge_seconds'] for x in costs),
            'final_seal_tool_receipt':'One external trusted transcript receipt after this process returns; separately settled, not recursively sealed.'}


def seal(receipts_sha):
    io=IO(BOOT_NS);intent,intent_sha=read_intent(io)
    io.publish(ROOT/'SEAL_STARTED',{'schema':'E21-seal-started-v1','id':intent['id'],'intent_sha256':intent_sha,'at_monotonic_ns':BOOT_NS})
    try:
        closure_raw=io.stdin(2097152,receipts_sha);external=io.parse(closure_raw)
        io.raw_once(INPUTS/'CLOSURE_RECEIPTS.json',closure_raw,2097152)
        obs,raw=io.obj(ROOT/'OBSERVATION.json');need(obs.get('intent_sha256')==intent_sha,'observation intent pin');rows=[]
        for index in range(TOOL_COUNT):
            path=ROOT/('TOOL_%02d.json'%index);rawpath=ROOT/('TOOL_%02d.raw'%index);inputpath=INPUTS/('TOOL_%02d.json'%index)
            exists=(path.exists(),rawpath.exists(),inputpath.exists())
            need(all(exists) or not any(exists),'orphan/partial retention index forbids pass')
            if not any(exists):continue
            meta,_=io.obj(path)
            keys={'schema','id','index','kind','raw_sha256','request_sha256','clock_domain_id','observed_after_tool_return_ns','external_request_id','trusted_input','outside_measured_interval'}
            need(set(meta)==keys and meta['schema']=='E21-retained-tool-v1' and type(meta['index']) is int and meta['index']==index,'retained metadata schema/index')
            raw=io.read(rawpath,TOOL_CAP,meta['raw_sha256']);need(io.read(inputpath,TOOL_CAP,meta['raw_sha256'])==raw,'retained original input differs')
            rows.append((meta,io.parse(raw)))
        accounting=checked_external_receipts(io,intent,rows,external)
        result=evaluate_trace(intent,obs,rows);result['external_machine_costs']=accounting
    except BaseException as exc:result={'state':'failed_or_uncertain_consumed','failure':error(exc),'original_slot_entered_no_retry':True,'operational_outcome_pass':False}
    result.update(schema='E21-coordinator-disposition-v1',id=intent['id'],intent_sha256=intent_sha,checkpoint=io.snapshot(),scientific_acceptance=False)
    io.publish(ROOT/'DISPOSITION.json',result);print(json.dumps({'id':intent['id'],'state':result['state'],'operational_outcome_pass':result['operational_outcome_pass']}));return 0 if result['operational_outcome_pass'] else 125


def main():
    ap=argparse.ArgumentParser(description=__doc__);sp=ap.add_subparsers(dest='mode',required=True)
    p=sp.add_parser('stage');p.add_argument('grant_sha');p.add_argument('entry_sha');p.add_argument('request_sha')
    p=sp.add_parser('commit');p.add_argument('grant_sha');p.add_argument('entry_sha');p.add_argument('request_sha')
    p=sp.add_parser('run');p.add_argument('launch_id');p.add_argument('grant_sha');p.add_argument('entry_sha')
    p=sp.add_parser('retain');p.add_argument('index',type=int);p.add_argument('raw_sha')
    p=sp.add_parser('seal');p.add_argument('receipts_sha');args=ap.parse_args()
    if args.mode=='stage':return stage(args.grant_sha,args.entry_sha,args.request_sha)
    if args.mode=='commit':return commit(args.grant_sha,args.entry_sha,args.request_sha)
    if args.mode=='run':return run_host(args.launch_id,args.grant_sha,args.entry_sha)
    if args.mode=='retain':return retain(args.index,args.raw_sha)
    return seal(args.receipts_sha)


if __name__=='__main__':
    try:sys.exit(main())
    except BaseException as exc:
        if isinstance(exc,SystemExit):raise
        print('HOST_BOUNDARY_REJECT_OR_CONSUMED_FAILURE '+error(exc),file=sys.stderr);sys.exit(125)
