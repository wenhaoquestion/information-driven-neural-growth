"""Integrate three fully read frozen sources without adding canonical proof credit."""
import copy, hashlib, json, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
B=Path(__file__).resolve().parents[2]
R=B.parent
O=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
assert not (O/'CORPUS_INTAKE.json').exists()
rp=O/'corpus/STAGED_MANUAL_SOURCES.json'
assert sha(rp)=='ff1886a9d3bdbdc531659472a299eed056cdea5c4fb7290d44924dde196400fd'
manifest=read(O/'corpus/MANIFEST.json')
for f in manifest['files']:
    p=R/f['path']
    assert p.is_file() and sha(p)==f['sha256'],f['path']
report=read(rp)
mp=B/'round4/manual_semantic_reviews.json'
manual=read(mp)
assert len(manual['sources'])==84
registry_hash=sha(B/'audit/claim_registry.json')
frozen=read(B/'audit/frozen_source_manifest.json')['files']+read(B/'round4/frozen_auxiliary_manifest.json')['files']
by_path={f['original_path']:f for f in frozen}
known={s['id'] for src in manual['sources'] for s in src['segments'] if s.get('id')}
sources=[]
for source in report['sources']:
    assert source['path'] not in {s['path'] for s in manual['sources']}
    row=by_path[source['path']]
    p=B/row['frozen_path']
    assert sha(p)==source['sha256']==row['sha256']
    lines=p.read_text().splitlines(keepends=True)
    covered=[]
    for s in source['segments']:
        a,z=s['lines'];covered.extend(range(a,z+1))
        assert ''.join(lines[a-1:z])==s['original_passage']
        assert hashlib.sha256(s['original_passage'].encode()).hexdigest()==s['passage_sha256']
        assert s['id'] not in known,s['id']
        known.add(s['id'])
    assert covered==list(range(1,len(lines)+1))
    manual['sources'].append(copy.deepcopy(source))
    sources.append({'path':source['path'],'sha256':source['sha256'],'lines':len(lines),'spans':len(source['segments'])})
for ext in report['external_dependency_nodes_proposed']:
    assert ext['id'] not in manual['external_dependency_nodes']
    manual['external_dependency_nodes'][ext['id']]={k:v for k,v in ext.items() if k!='id'}
for comp in report['comparisons']:
    a=B/by_path[comp['reviewed_source']]['frozen_path']
    z=B/by_path[comp['comparison_source']]['frozen_path']
    assert sha(a)==comp['reviewed_sha256'] and sha(z)==comp['comparison_sha256']
    aa=a.read_text().splitlines(keepends=True);zz=z.read_text().splitlines(keepends=True)
    for block in comp['exact_matching_blocks_at_least_five_lines']:
        i,j=block['reviewed_lines'];u,v=block['comparison_lines']
        assert aa[i-1:j]==zz[u-1:v]
        assert hashlib.sha256(''.join(aa[i-1:j]).encode()).hexdigest()==block['passage_sha256']
manual['next_task']='Continue unchecked full-source main results and includes; resolve staged sigmoid/Brier birth, 24-event release, SSD-model and work-proxy obligations only after global semantic dedup. B3 proof integration is separate; no empirical or whole-corpus completion follows.'
manual.setdefault('audit_corrections',[]).append({'scope':'F07 full Phase3 main/findings and Phase4 neural experiment source pass','finding':'Preserve positive-margin gate context, binary sigmoid/Brier versus CE models, reset versus retained-global-step Adam, fixed-pair e-products and post-decision data release as distinct domains.','receipt':'round4/resume_F07/CORPUS_INTAKE.json','proof_credit':0})
write(mp,manual)
with (O/'corpus_render.log').open('w') as f:
    result=subprocess.run([sys.executable,str(B/'scripts/registry_round4.py')],cwd=B,stdout=f,stderr=subprocess.STDOUT)
assert result.returncode==0,(O/'corpus_render.log').read_text()
assert sha(B/'audit/claim_registry.json')==registry_hash
inventory=read(B/'round4/source_semantic_inventory.json')
assert len(inventory['sources'])==87
total_lines=sum(s['line_count'] for s in inventory['sources'])
copies=sum(len(s['exact_byte_copy_paths']) for s in inventory['sources'])
receipt={'created_utc':datetime.now(timezone.utc).isoformat(),'source_report':str(rp.relative_to(B)),'source_report_sha256':sha(rp),'parent_full_source_read':'round4/resume_F07/PARENT_SOURCE_READ.json','parent_review':'All94 segment classifications, scoped assertions and qualifications independently read; exact frozen bytes/passages and six comparison blocks verified.','new_sources':sources,'new_source_lines':932,'new_spans':94,'full_distinct_sources':87,'full_source_lines':total_lines,'exact_byte_copies':copies,'canonical_records_added':0,'canonical_registry_unchanged':True,'proof_credit':0,'qualified_variants':report['qualified_variants'],'standalone_candidates':report['standalone_candidate_obligations'],'semantic_denominator_complete':False,'manual_sha256':sha(mp)}
assert total_lines==22682
write(O/'CORPUS_INTAKE.json',receipt)
print(json.dumps({k:v for k,v in receipt.items() if k not in ['qualified_variants','standalone_candidates','new_sources']}))
