"""Finite precommit persistence of two actual parent-helper provider objects.
No authority creation, runtime preparation, target entry, retry or temporary file.
The trusted coordinator supplies genuine objects; this module cannot attest provenance.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import shlex
import stat
import sys

ROOT=Path(__file__).absolute().parent
RUNTIME_ROOT=ROOT.parent/'real_fair_execution_v8_candidate'
PYTHON='/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12'
PYTHON_SHA='494f72dd95d0dc196169c5821219fc6cfa9c1ef582332b95b53874b10acea6e0'
PARENT_SHA='d59cda94029d0250fe0548db1554bdda968aafef0355f49cabef5ff8421978e7'
REVIEW='R04-F26-ADMIN-RETENTION-DELTA-REVIEW01'
ENV={'LC_ALL':'C','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','VECLIB_MAXIMUM_THREADS':'1','__CF_USER_TEXT_ENCODING':'0x1F5:0x0:0x0'}
FILES=('prepare.provider.json','verify.provider.json')
CAP=65536
INPUT_CAP=2*CAP+4096
STRING_CAP=16384
NODE_CAP=4096
DEPTH_CAP=24
CHUNK_CAP=12*STRING_CAP+16
FLAGS=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
FUTURE={'review':RUNTIME_ROOT/'review/CANDIDATE_EXECUTABLE_RESOURCE_REVIEW.json','entry':RUNTIME_ROOT/'admissions/ENTRY_APPROVAL.json','coordinator':RUNTIME_ROOT/'review/COORDINATOR_ACCEPTANCE.json','runtime_spec':RUNTIME_ROOT/'admissions/RUNTIME_SPEC.json','grant':RUNTIME_ROOT/'admissions/RUNTIME_ADMISSION.json'}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def hex64(x):return type(x) is str and len(x)==64 and all(c in '0123456789abcdef' for c in x)

def integer(s):
    need(len(s)<=79 and len(s.lstrip('-'))<=78,'integer literal limit')
    n=int(s);need(abs(n)<2**256,'integer range');return n

def floating(s):
    need(len(s)<=129,'float literal limit');n=float(s);need(math.isfinite(n),'finite float');return n

def pairs(items):
    need(len(items)<=NODE_CAP,'object member count');d={}
    for k,v in items:need(k not in d,'duplicate JSON key');d[k]=v
    return d

def bad_constant(s):raise ValueError('nonfinite JSON constant')

def decode(raw):
    return json.loads(raw,object_pairs_hook=pairs,parse_int=integer,parse_float=floating,parse_constant=bad_constant)

def tree(value,limit):
    stack=[(value,0)];nodes=0;chars=0
    while stack:
        v,d=stack.pop();nodes+=1;need(nodes<=limit and d<=DEPTH_CAP,'finite JSON structure')
        if type(v) is dict:
            for k,x in v.items():need(type(k) is str,'string keys');stack.append((k,d+1));stack.append((x,d+1))
        elif type(v) is list:stack.extend((x,d+1) for x in v)
        elif type(v) is str:
            need(len(v)<=STRING_CAP,'bounded string');chars+=len(v);need(chars<=INPUT_CAP,'aggregate strings')
        elif type(v) is int:need(abs(v)<2**256,'integer range')
        elif type(v) is float:need(math.isfinite(v),'finite float')
        else:need(v is None or type(v) is bool,'JSON primitive')
    return nodes

def encode_record(value):
    tree(value,NODE_CAP);chunks=[];total=0
    enc=json.JSONEncoder(sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
    for chunk in enc.iterencode(value):
        need(len(chunk)<=CHUNK_CAP,'encoder chunk bound');total+=len(chunk)
        need(total+1<=CAP,'complete receipt exceeds64KiB; no truncated success');chunks.append(chunk.encode('ascii'))
    return b''.join(chunks)+b'\n'

def parent_request(mode):
    argv=['/usr/bin/env','-i']+[k+'='+ENV[k] for k in sorted(ENV)]+[PYTHON,'-I','-S','-B',str(RUNTIME_ROOT/'prepare_runtime_parents.py'),mode]
    return {'cmd':shlex.join(argv),'workdir':str(RUNTIME_ROOT),'yield_time_ms':30000,'max_output_tokens':2048}

def prepare_records(raw):
    need(type(raw) is bytes and len(raw)<=INPUT_CAP,'bounded complete input')
    bundle=decode(raw);tree(bundle,2*NODE_CAP)
    need(type(bundle) is dict and set(bundle)=={'schema','records'} and bundle['schema']=='E23-parent-provider-pair-input-v1','pair schema')
    records=bundle['records'];need(type(records) is list and len(records)==2,'two actual observations')
    outputs=[];helpers=[];common=[];ids=[]
    for mode,row in zip(('prepare','verify'),records):
        need(type(row) is dict and set(row)=={'mode','coordinator_envelope','provider'} and row['mode']==mode,'fixed order and record fields')
        e=row['coordinator_envelope'];keys={'schema','observation_id','task','slot','seed','review_task','source_manifest_sha256','parent_source_sha256','runtime_sha256','authority_pins','authority_and_history_checked','complete_response_observed'}
        need(type(e) is dict and set(e)==keys and e['schema']=='E23-trusted-coordinator-envelope-v1','coordinator envelope')
        need(type(e['observation_id']) is str and len(e['observation_id'])==32 and all(c in '0123456789abcdef' for c in e['observation_id']),'coordinator observation id, not native id')
        need(e['task']=='R04-E19-CANDIDATE-INTEGRATION01' and e['slot']=='FAIR01/main/20114300/candidate/attempt01' and type(e['seed']) is int and e['seed']==20114300 and e['review_task']==REVIEW,'fixed target identity')
        need(hex64(e['source_manifest_sha256']) and e['parent_source_sha256']==PARENT_SHA and e['runtime_sha256']==PYTHON_SHA,'source and runtime declarations')
        need(e['authority_and_history_checked'] is True and e['complete_response_observed'] is True,'trusted coordinator assertions required; not self-certification')
        pins=e['authority_pins'];need(type(pins) is dict and set(pins)==set(FUTURE),'five authority declarations')
        for key,path in FUTURE.items():need(type(pins[key]) is dict and set(pins[key])=={'path','sha256'} and pins[key]['path']==str(path) and hex64(pins[key]['sha256']),'authority path/digest declaration')
        p=row['provider'];need(type(p) is dict and set(p)=={'tool','request','response'} and p['tool']=='exec_command' and p['request']==parent_request(mode),'exact actual parent request')
        response=p['response'];need(type(response) is dict and type(response.get('exit_code')) is int and response['exit_code']==0 and response.get('session_id') is None,'complete successful provider return')
        wait=response.get('wall_time_seconds');need(type(wait) in (int,float) and math.isfinite(wait) and wait>=0,'provider wait field, not lifecycle time')
        if 'original_token_count' in response:need(type(response['original_token_count']) is int and 0<=response['original_token_count']<=2048,'nontruncated output token metadata')
        out=response.get('output');need(type(out) is str,'actual output string');outbytes=out.encode('utf-8');need(len(outbytes)<=8192,'parent output bound')
        helper=decode(outbytes);tree(helper,NODE_CAP)
        need(type(helper) is dict and helper.get('schema')=='E22-three-parent-result-v1' and helper.get('mode')==mode and helper.get('prepared_or_verified') is True and helper.get('execution_admission') is False and helper.get('target_consumed_by_this_step') is False,'successful parent helper observation')
        need('failure' not in helper and helper.get('precommit_HOLD') is not True and helper.get('unknown_native_effects_possible') is not True,'no contradictory failure or uncertainty')
        parents=helper.get('parents');need(type(parents) is list and len(parents)==3,'three parent identities')
        for name,parent in zip(('outer_runs','runs','overhead'),parents):
            need(type(parent) is dict and set(parent)=={'name','device','inode','mode','owner'} and parent['name']==name and parent['mode']==0o700,'parent identity shape')
            need(all(type(parent[k]) is int and parent[k]>=0 for k in ('device','inode','mode','owner')),'finite parent metadata')
        helpers.append(helper);common.append({k:v for k,v in e.items() if k!='observation_id'});ids.append(e['observation_id'])
        result={'schema':'E23-retained-parent-provider-v1','mode':mode,'coordinator_envelope':e,'provider_object_representation':p,'provider_representation_scope':'Actual object field values, not original transport bytes; output string preserved exactly. chunk_id retains provider chunk meaning.','parsed_helper_result':helper}
        outputs.append(encode_record(result))
    need(ids[0]!=ids[1] and common[0]==common[1] and helpers[0]['parents']==helpers[1]['parents'],'same authority/source and three directory identities across prepare/verify')
    return outputs

def open_root(root):
    p=Path(root);need(p.is_absolute() and str(p)==str(root) and '..' not in p.parts and len(p.parts)<=64 and len(str(p).encode())<=4096,'bounded canonical root')
    fd=os.open(p.anchor,FLAGS)
    try:
        for part in p.parts[1:]:
            nxt=os.open(part,FLAGS,dir_fd=fd);os.close(fd);fd=nxt
        st=os.fstat(fd);need(stat.S_ISDIR(st.st_mode) and st.st_uid==os.geteuid() and not(stat.S_IMODE(st.st_mode)&0o022),'existing owned root, no writable peers')
        return fd
    except BaseException:os.close(fd);raise

def identity(st):return (st.st_dev,st.st_ino,st.st_uid,stat.S_IMODE(st.st_mode),st.st_nlink)

def blank():return {'schema':'E23-retention-result-v1','pair_persisted':False,'created':[],'files':[],'target_consumed_by_this_step':False,'execution_admission':False}

def persist(root,raw,report,io=os):
    encoded=prepare_records(raw);report['input_sha256']=hashlib.sha256(raw).hexdigest();fd=open_root(root)
    try:
        for name in FILES:
            try:os.stat(name,dir_fd=fd,follow_symlinks=False)
            except FileNotFoundError:continue
            raise ValueError('existing final or partial receipt; no overwrite/retry')
        for name,data in zip(FILES,encoded):
            out=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd);report['created'].append(name)
            try:
                initial=os.fstat(out);need(stat.S_ISREG(initial.st_mode) and initial.st_uid==os.geteuid() and stat.S_IMODE(initial.st_mode)==0o600 and initial.st_nlink==1 and initial.st_size==0,'new owned0600 regular file')
                pos=0;view=memoryview(data)
                while pos<len(data):
                    n=io.write(out,view[pos:]);need(type(n) is int and 0<n<=len(data)-pos,'positive bounded write progress');pos+=n
                io.fsync(out);io.fsync(fd)
                after=os.fstat(out);need(identity(after)==identity(initial) and after.st_size==len(data),'written file identity/size')
            finally:os.close(out)
            inp=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
            try:
                before=os.fstat(inp);need(identity(before)==identity(initial) and before.st_size==len(data),'readback identity/size')
                pieces=[];total=0
                while total<=len(data):
                    chunk=io.read(inp,min(65536,len(data)+1-total));need(type(chunk) is bytes and len(chunk)<=len(data)+1-total,'bounded read progress')
                    if not chunk:break
                    pieces.append(chunk);total+=len(chunk)
                back=b''.join(pieces);need(back==data,'complete readback equality; no truncation')
                end=os.fstat(inp);entry=os.stat(name,dir_fd=fd,follow_symlinks=False);need(identity(end)==identity(entry)==identity(initial) and end.st_size==entry.st_size==len(data),'final file identity')
                sha=hashlib.sha256(data).hexdigest();need(hashlib.sha256(back).hexdigest()==sha,'readback digest')
                decoded=decode(back);need(type(decoded) is dict and decoded.get('schema')=='E23-retained-parent-provider-v1','readback parse')
            finally:os.close(inp)
            report['files'].append({'name':name,'bytes':len(data),'sha256':sha,'device':initial.st_dev,'inode':initial.st_ino})
    finally:os.close(fd)
    report['pair_persisted']=True
    return report

def main():
    report=blank()
    try:
        need(len(sys.argv)==2 and len(sys.argv[1])<=INPUT_CAP,'one bounded payload argument')
        raw=sys.argv[1].encode('utf-8');need(len(raw)<=INPUT_CAP,'bounded UTF8 argument');persist(str(ROOT),raw,report)
    except BaseException as exc:
        report['pair_persisted']=False
        report['failure']=type(exc).__name__+':'+str(exc)[:128];report['precommit_HOLD']=True;report['unknown_native_effects_possible']=True
    raw=(json.dumps(report,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')
    need(len(raw)<=4096,'bounded final stdout');sys.stdout.buffer.write(raw);sys.stdout.buffer.flush()
    return 0 if report['pair_persisted'] else 125

if __name__=='__main__':sys.exit(main())
