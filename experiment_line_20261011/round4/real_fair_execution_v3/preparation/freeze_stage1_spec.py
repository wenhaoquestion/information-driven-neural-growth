"""Freeze the completed E16 Stage1 source specification; never create admission."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent.parent
ROOT=BASE.parents[2]
OLD=BASE.parent/'real_fair_execution_v2'
TASK='R04-E16-BOUNDED-IO-SCREENED01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p),'sha256':sha(p)}
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def build(resource_path,test_plan,test_result):
    assert not (ROOT/'research/continuous_20261012/STOP.json').exists()
    assert json.loads((ROOT/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
    for p in (resource_path,test_plan,test_result):assert p.is_file()
    assert not (BASE/'admissions/RUNTIME_ADMISSION.json').exists()
    a=json.loads((BASE/'admissions/RUNTIME_SPEC_E15_BASELINE.json').read_text())
    a.update(task=TASK,state='source_ready_for_independent_delta_review',execution_admission=False)
    for cmd in a['commands'].values():
        for i,value in enumerate(cmd):
            if value.startswith(str(OLD)+'/'):cmd[i]=str(BASE)+value[len(str(OLD)):]
    a['paths']={k:str(BASE)+v[len(str(OLD)):] for k,v in a['paths'].items()}
    a['import_paths']=[str(BASE) if p==str(OLD) else p for p in a['import_paths']]
    a['entry_policy']['path']=str(BASE/'admissions/ENTRY_APPROVAL.json')
    a['entry_policy']['requires']['task']=TASK
    a['runtime_dependencies']=pin(BASE/'metadata/RUNTIME_DEPENDENCIES.json')
    a['resource_contract']=pin(resource_path)
    sources={}
    for oldpath,oldhash in a['source_files'].items():
        p=Path(oldpath)
        if p.parent==OLD:p=BASE/p.name
        elif p==OLD/'metadata/RUNTIME_DEPENDENCIES.json':p=BASE/'metadata/RUNTIME_DEPENDENCIES.json'
        else:assert sha(p)==oldhash, 'Historical source changed: '+str(p)
        sources[str(p)]=sha(p)
    for p in sorted(BASE.glob('*.py'))+[BASE/'metadata/RESOURCE_LIMIT_PROPOSAL.json',resource_path]:sources[str(p)]=sha(p)
    assert len(sources)+5<=128 and len(canonical(sources))<=65536
    assert sum(Path(p).stat().st_size for p in sources)+131072+1048576+131072+131072+16384<=16777216
    a['source_files']=sources
    a['nonlearning_test_evidence']={'aggregate_output_bytes_cap':8388608,'cumulative_command_seconds_cap':60,'plan':pin(test_plan),'results':pin(test_result),'results_must_match_final_production_source_hashes':True,'historical_E15_evidence':str(BASE/'history/E15_checkpoint/revisions/nonlearning_tests_r2/RESULT_REVIEW.json')}
    a['review_prerequisites']=['Actual exact independent F22 delta pass for final source map, resource envelope and changed-guard test evidence.','Actual coordinator acceptance bound to the same spec and F22 review; explicit same-E16 Stage2 continuation.','Source size/count and five exact future documents remain within reviewed admission_policy bounds; only genuine hashes may replace placeholders.','All peer and child command work is closed before target takes both v2 coordination slots.','Original screened/20114300/attempt01 only; first target phase entry consumes the physical slot even on startup failure.']
    raw=canonical(a)+b'\n';assert len(raw)<=131072
    out=BASE/'admissions/RUNTIME_SPEC.json';out.write_bytes(raw)
    manifest={'schema':'E16-source-manifest-v1','task':TASK,'state':'source_ready_for_independent_delta_review','execution_admission':False,'runtime_spec':pin(out),'source_files':sources,'future_document_additions':5,'immutable_scientific_design_sha256':a['scientific_design_sha256'],'resource_contract':a['resource_contract']}
    (BASE/'SOURCE_MANIFEST.json').write_bytes(canonical(manifest)+b'\n')
    return {'source_count':len(sources),'effective_source_count_after_real_documents':len(sources)+5,'runtime_spec_sha256':sha(out),'runtime_spec_bytes':len(raw),'source_manifest_sha256':sha(BASE/'SOURCE_MANIFEST.json')}
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--resource',type=Path,required=True);p.add_argument('--test-plan',type=Path,required=True);p.add_argument('--test-result',type=Path,required=True);x=p.parse_args()
    print(json.dumps(build(x.resource.resolve(),x.test_plan.resolve(),x.test_result.resolve()),sort_keys=True))
