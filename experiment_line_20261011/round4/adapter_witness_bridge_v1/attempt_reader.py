"""Read existing one-use outer lifecycle bytes. Never creates a capability.

Even matching records cannot prove historical Popen ownership, pipe nonce
consumption, continuous supervision or post-certificate acknowledgement. A live
external supervisor retains those obligations; these facts are only crosschecks.
"""
from pathlib import Path
from journal_reader import FrozenFiles, Rejected, need, keys, integer, equal, parse, canonical, sha, hex64
SCHEMA='R04-E05-R1-attempt-v1'


def parse_attempt(root,inventory,expected_spec,id_claim_raw,id_claim_sha256,journals,*,require_scientific=False):
    try:return _parse(root,inventory,expected_spec,id_claim_raw,id_claim_sha256,journals,require_scientific)
    except (KeyError,TypeError,ValueError,IndexError,OverflowError,OSError,RecursionError,AttributeError) as e:
        if isinstance(e,Rejected):raise
        raise Rejected('malformed lifecycle: '+type(e).__name__) from e


def _parse(root,inventory,spec,id_raw,id_sha,journals,scientific):
    need(type(spec)is dict and type(journals)is dict,'external binding containers')
    required=('attempt_id','mode','sources','config','plan_path','plan_sha256','resource_limits','resource_receipt_path','output_root','command','validator','source_freeze_path','source_freeze_sha256','aggregate_root')
    need(all(k in spec for k in required),'incomplete expected attempt spec')
    for k in ('sources','config','resource_limits','validator'):need(type(spec[k])is dict,'spec object field')
    need(type(spec['command'])is list and spec['command'] and all(type(x)is str for x in spec['command']),'exact command')
    for k in ('attempt_id','plan_path','resource_receipt_path','output_root','source_freeze_path','aggregate_root'):need(type(spec[k])is str and spec[k],'spec text')
    for k in ('plan_sha256','source_freeze_sha256'):hex64(spec[k])
    for path,digest in spec['sources'].items():need(type(path)is str and Path(path).is_absolute(),'spec source path');hex64(digest)
    keys(spec['validator'],('path','entrypoint','sha256'));hex64(spec['validator']['sha256'])
    f=FrozenFiles(root,inventory,max_bytes=32*1024**2,allowed_empty_dirs=('trials',))
    def read(path):
        raw=f.get(path,1024**2);v=parse(raw,True);need(type(v)is dict,'outer record');return v,sha(raw)
    claim,ch=read('claim.json');keys(claim,('schema','reserved_by_pid','reserved_at_ns','spec','spec_sha256'))
    equal(claim['spec'],spec);equal(claim['schema'],SCHEMA);equal(claim['spec_sha256'],sha(canonical(spec)))
    integer(claim['reserved_by_pid'],1);integer(claim['reserved_at_ns'])
    need(type(id_raw)is bytes and sha(id_raw)==hex64(id_sha),'irreversible claim hash')
    equal(parse(id_raw,True),dict(schema=SCHEMA,attempt_id=spec['attempt_id'],root=str(f.root),spec_sha256=claim['spec_sha256']))
    need(spec['mode'] in ('engineering','scientific'),'mode');mock=spec.get('mock_process_fixture',False);need(type(mock)is bool,'mock flag')
    if scientific:need(spec['mode']=='scientific' and mock is False,'engineering/mock certificate excluded')
    start,st=read('start.json');keys(start,('schema','claim_sha256','spec_sha256','parent_pid','nonce_sha256','mock_process_fixture'))
    equal([start['schema'],start['claim_sha256'],start['spec_sha256'],start['parent_pid'],start['mock_process_fixture']],[SCHEMA,ch,claim['spec_sha256'],claim['reserved_by_pid'],mock]);hex64(start['nonce_sha256'])
    child,cs=read('child_started.json');keys(child,('schema','claim_sha256','start_sha256','child_pid','parent_pid','mock_process_fixture'))
    integer(child['child_pid'],1);equal(child,dict(schema=SCHEMA,claim_sha256=ch,start_sha256=st,child_pid=child['child_pid'],parent_pid=start['parent_pid'],mock_process_fixture=mock))
    exit_record,ex=read('exit.json');keys(exit_record,('schema','claim_sha256','start_sha256','child_pid','parent_pid','exit_code','reaped','unresolved_process','mock_process_fixture','observed_at_ns','observation'))
    integer(exit_record['observed_at_ns']);need(exit_record['observed_at_ns']>=claim['reserved_at_ns'],'exit predates claim')
    equal(exit_record,{**child,'exit_code':0,'reaped':True,'unresolved_process':False,'observed_at_ns':exit_record['observed_at_ns'],'observation':'mock engineering fixture' if mock else 'owned Popen.poll/waitpid'})
    report,rh=read('child_report.json');keys(report,('schema','claim_sha256','start_sha256','child_started_sha256','child_pid','parent_pid','success','scientific_poison','mock_process_fixture','trials','result'))
    equal({k:v for k,v in report.items() if k not in ('trials','result')},dict(schema='R04-E05-R1-child-report-v1',claim_sha256=ch,start_sha256=st,child_started_sha256=cs,child_pid=child['child_pid'],parent_pid=start['parent_pid'],success=True,scientific_poison=False,mock_process_fixture=mock))
    need(type(report['trials'])is list and type(report['result'])is dict,'child report containers')
    names=set();roots=set()
    for row in report['trials']:
        keys(row,('name','fixture','root','identity_sha256','poisoned','failure'));need(type(row['name'])is str and row['name'] and row['name'] not in names,'duplicate trial');names.add(row['name'])
        need(type(row['fixture'])is bool and row['poisoned'] is False and row['failure'] is None,'failed/poisoned trial')
        if scientific:need(row['fixture'] is False,'fixture is not scientific')
        stem='trials/'+sha(row['name'].encode())[:24]+'/'
        trial,_=read(stem+'trial.json');keys(trial,('schema','name','fixture','root','claim_sha256'))
        equal({k:v for k,v in trial.items() if k!='root'},dict(schema=SCHEMA,name=row['name'],fixture=row['fixture'],claim_sha256=ch))
        trial_root=Path(spec['output_root'])/'fixtures'/sha(row['name'].encode())[:24];equal(trial['root'],str(trial_root))
        binding,_=read(stem+'journal.json');keys(binding,('trial_name','claim_sha256','identity','identity_sha256'))
        identity=binding['identity'];keys(identity,('root','sources','config','limits_identity'))
        need(type(row['root'])is str and row['root'] not in roots and row['root'] in journals,'duplicate/missing bound Journal');roots.add(row['root'])
        need(trial_root in Path(row['root']).parents,'Journal outside one-use trial namespace')
        equal(binding,dict(trial_name=row['name'],claim_sha256=ch,identity=identity,identity_sha256=sha(canonical(identity))))
        equal(row['identity_sha256'],binding['identity_sha256']);equal(identity['root'],row['root'])
        journal=journals[row['root']];ji=journal['identity']
        equal(identity,dict(root=row['root'],sources=ji['sources'],config=ji['config'],limits_identity=ji))
        # Actual source map and config are independently sealed in expected_spec;
        # only subselected exact maps are permitted by the live emitter.
        need(all(spec['sources'].get(k)==v for k,v in ji['sources'].items()),'Journal sources not in frozen attempt')
        if f.root in Path(row['root']).parents:
            prefix=str(Path(row['root']).relative_to(f.root))+'/'
            for rel,digest in journal['file_inventory'].items():need(sha(f.get(prefix+rel,32*1024**2))==digest,'nested Journal bytes differ')
    need(roots==set(journals),'unreported Journal')
    certificates=[p for p in ('certificate.json','reconciliation_certificate.json') if p in inventory]
    need(len(certificates)<=1,'ambiguous repeated certificate')
    certificate_hash=None
    if certificates:
        cert,certificate_hash=read(certificates[0]);keys(cert,('schema','claim_sha256','kind','mock_process_fixture','fresh_reconciliation','approval','evidence','published_by_pid','published_at_ns'))
        equal([cert['schema'],cert['claim_sha256'],cert['kind'],cert['mock_process_fixture']],['R04-E05-R1-certificate-v1',ch,spec['mode'],mock])
        integer(cert['published_by_pid'],1);integer(cert['published_at_ns']);need(type(cert['fresh_reconciliation'])is bool,'reconciliation flag')
        need(type(cert['evidence'])is dict and cert['evidence'].get('kind')==spec['mode'] and cert['evidence'].get('attempt_claim_sha256')==ch,'certificate evidence identity')
        e=cert['evidence']
        need(e.get('schema')=='R04-E05-R1-evidence-v1' and e.get('accepted') is True and e.get('plan_sha256')==spec['plan_sha256'] and e.get('mock_process_fixture',False)==mock,'certificate evidence schema/plan')
        need(type(e.get('resource_summary'))is dict and type(e.get('evidence_files'))is dict and type(e.get('validated_trial_roots'))is list,'certificate evidence containers')
        released=e['validated_trial_roots'];need(all(type(x)is str for x in released) and len(released)==len(set(released)) and set(released)<=roots and (not mock or not released),'certificate root scope')
        for path,digest in e['evidence_files'].items():need(type(path)is str and Path(path).is_absolute(),'evidence path');hex64(digest)
        if scientific:need(cert['kind']=='scientific' and not mock,'engineering certificate excluded')
    f.consume() # orphan trial, poison, temp, second start/report, unknown files reject
    return dict(kind='lifecycle-byte-crosscheck',claim_sha256=ch,start_sha256=st,child_started_sha256=cs,child_report_sha256=rh,exit_sha256=ex,certificate_sha256=certificate_hash,
                irreversible_id_claim_path=str(Path(spec['aggregate_root'])/'outer_attempt_ids'/(sha(spec['attempt_id'].encode())+'.json')),
                matched_journal_roots=sorted(roots),mode=spec['mode'],authority=False,scientific_acceptance=False,validated_trial_roots=[],
                external_supervision_required=True,certificate_acknowledgement_proven=False,external_bound_source_plan_resource_files_reverified=False)
