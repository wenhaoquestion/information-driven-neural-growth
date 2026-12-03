"""Integrate independently read source annotations; never grant proof credit."""
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
ROOT = BASE.parent
OUT = Path(__file__).resolve().parent / 'semantic_intake'
OUT.mkdir(exist_ok=True)
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p, d): p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
control = read(ROOT/'research/continuous_20261012/CONTROL.json')
assert control['mode'] == 'active'
assert not (ROOT/'research/continuous_20261012/STOP.json').exists()
assert next(w for w in control['workers'] if w['role']=='formal')['thread_id'] == '01a1343d-d22e-7ac1-82ff-2bb0b2f3f809'
assert read(BASE/'round4/CORPUS_RECOVERY_HANDOFF_20261013.json')['ownership_relinquished']
manual_path = BASE/'round4/manual_semantic_reviews.json'
registry_path = BASE/'audit/claim_registry.json'
manual = read(manual_path)
registry = read(registry_path)
before_claims = {c['id']: (c['status'], c['statement_sha256'], c['canonical_source'], c['original_statement']) for c in registry['claims']}
for p in [manual_path, registry_path]:
    backup = OUT / ('before_' + p.name)
    if backup.exists():
        assert not (OUT/'RECEIPT.json').exists() and backup.read_bytes()==p.read_bytes(), 'Inspect existing intake before reapplying.'
    else:
        backup.write_bytes(p.read_bytes())
known_ids = {s['id'] for r in manual['sources'] for s in r['segments'] if s.get('id')}
registry_ids = set(before_claims)
receipts = []
for family in ['phase3', 'phase9']:
    report_path = BASE/f'round4/delegated_semantic_reviews/{family}_20261013.json'
    report = read(report_path)
    for ext in report.get('external_dependency_nodes_proposed', []):
        manual['external_dependency_nodes'].setdefault(ext['id'], {k:v for k,v in ext.items() if k!='id'})
    for source in report['sources']:
        assert source['path'] not in {s['path'] for s in manual['sources']}
        frozen = BASE/'audit/frozen_sources'/source['path']
        assert sha(frozen) == source['sha256']
        lines = frozen.read_text().splitlines(keepends=True)
        assert len(lines) == source['line_count']
        all_lines=[]
        segments=[]
        for index, original in enumerate(source['segments'], 1):
            s=copy.deepcopy(original)
            start,end=s['lines']; all_lines.extend(range(start,end+1))
            passage=''.join(lines[start-1:end])
            if 'original_passage' in s:
                assert s['original_passage']==passage, (source['path'],start)
            if 'passage_sha256' in s:
                assert s['passage_sha256']==hashlib.sha256(passage.encode()).hexdigest()
            prior_id=s.get('id')
            if prior_id in known_ids or prior_id in registry_ids:
                s['semantic_relation_to_existing_id']={'id':prior_id,'relation':'source_occurrence_with_explicit_context; no proof transfer'}
                s['id']=prior_id+'-occ-F06-'+family+'-'+str(index)
                if prior_id in registry_ids:
                    s['parent_claim_ids']=list(dict.fromkeys(s.get('parent_claim_ids',[])+[prior_id]))
                else:
                    s['dependencies']=list(dict.fromkeys(s.get('dependencies',[])+[prior_id]))
            elif not prior_id:
                s['id']='SRC-F07-F06-'+s['local_review_id']
            assert s['id'] not in known_ids, s['id']
            known_ids.add(s['id'])
            s['formal_status']='not_reviewed_against_lean'
            s['source_review_provenance']={'report':str(report_path.relative_to(BASE)), 'report_sha256':sha(report_path), 'parent_intake':'R04-F06 independent source/context read and exact byte/range checks'}
            segments.append(s)
        assert all_lines==list(range(1,len(lines)+1)), source['path']
        manual['sources'].append({'path':source['path'],'sha256':source['sha256'],'read_scope':'Full source read by delegated reviewer; recovery parent independently read raw mathematical passages, model contexts and conclusions, and validated exact hashes, all contiguous spans and duplicate comparisons. Includes retain separate obligations. No mathematical proof credit.', 'segments':segments})
        receipts.append({'path':source['path'],'sha256':sha(frozen),'lines':len(lines),'spans':len(segments),'report_sha256':sha(report_path)})
    # Exact duplicate comparisons are checked directly, not inferred from text similarity.
    for comparison in report.get('comparisons',[]):
        a=BASE/'audit/frozen_sources'/comparison['reviewed_source']
        b=BASE/'audit/frozen_sources'/comparison['comparison_source']
        assert sha(b)==comparison['comparison_sha256']
        aa=a.read_text().splitlines(keepends=True);bb=b.read_text().splitlines(keepends=True)
        for block in comparison['exact_matching_blocks_at_least_five_lines']:
            x,y=block['reviewed_lines'];u,v=block['comparison_lines']
            assert aa[x-1:y]==bb[u-1:v]

unsigned_path='phase3/research/unsigned_diagnostic/manuscript__theory.tex'
unsigned=(BASE/'audit/frozen_sources'/unsigned_path).read_text().splitlines(keepends=True)
signed=(BASE/'audit/frozen_sources/phase3/manuscript/theory.tex').read_text().splitlines(keepends=True)
assert unsigned[:194]==signed[:194]
corrected=[]
for cid, variant in [('F03-theory-thm-reset-cost','VAR-F03-unsigned-reset-cost'),('F03-theory-thm-shared-evidence','VAR-F03-unsigned-shared-evidence')]:
    c=next(c for c in registry['claims'] if c['id']==cid)
    occ=next(o for o in c['source_occurrences'] if o['path']==unsigned_path)
    a,b=occ['line_start'],occ['line_end']; x,y=c['canonical_source']['line_start'],c['canonical_source']['line_end']
    assert unsigned[a-1:b]==signed[x-1:y]
    previous=copy.deepcopy(occ)
    occ['mapping']='printed_statement_duplicate_with_distinct_ambient_model'
    occ['context_variant_obligation']=variant
    occ['full_file_completion_claimed']=False
    occ['context_fidelity']={'historical':'K>=1; unsigned positive modules and raw labels; posterior=1/2+theta', 'canonical':'Even K>=2; alternating known signs, signed modules/labels; posterior=1/2+s_t*theta', 'disposition':'Retain distinct scoped obligation or prove a common generalized model and both specializations; no automatic proof transfer. Canonical intercept-insufficiency does not hold for unsigned all-positive model.'}
    corrected.append({'claim_id':cid,'previous_occurrence':previous,'new_occurrence':copy.deepcopy(occ)})

for key,scope in {
    'EXT-chebyshev-identity':'Chebyshev polynomial identity T_m(cos theta)=cos(m theta), endpoint continuation and degree.',
    'EXT-differentiability':'First order differentiability limit for the displayed finite weighted Jensen gap, with exact scale cancellation.',
    'EXT-geometric-sine-sum':'Finite geometric-sum bound |sin(m theta)|<=m sin(theta) on the source interval.',
    'EXT-harmonic-number-asymptotics':'H_m=log(m)+O(1) and H_(2m)-H_m=log(2)+o(1).',
    'EXT-two-point-weighted-variance':'Exact two-point weighted variance ab/(a+b)*(x-y)^2 for positive weights.',
    'EXT-weighted-variance-identity':'Quadratic Jensen gap is one-half the weighted variance; preserve original positive weights.',
}.items():
    manual['external_dependency_nodes'].setdefault(key,{'scope':scope,'status':'source-used mathematical dependency; kernel proof and external attribution not established by this source pass'})
allowed=known_ids|registry_ids|set(manual['external_dependency_nodes'])
missing={ref for source in manual['sources'] for s in source['segments'] for ref in s.get('dependencies',[])+s.get('parent_claim_ids',[]) if ref not in allowed}
assert not missing, sorted(missing)
manual['audit_corrections'].append({'scope':'R04-F06 Phase3 unsigned source occurrences','finding':'Identical printed theorem bodies do not preserve ambient K/sign/model assumptions.', 'receipt':'round4/recovery_F06/semantic_intake/RECEIPT.json','proof_credit':0})
manual['next_task']='Adjudicate four unnumbered Phase3 candidates and two unsigned context variants globally; continue the three named Phase4 source files. Preserve all original proof routes and incomplete denominator.'
assert before_claims=={c['id']:(c['status'],c['statement_sha256'],c['canonical_source'],c['original_statement']) for c in registry['claims']}
save(manual_path, manual)
save(registry_path, registry)
save(OUT/'RECEIPT.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'task_id':'R04-F06-FRESH-RECOVERY','sources':receipts,'new_source_lines':sum(r['lines'] for r in receipts),'new_spans':sum(r['spans'] for r in receipts),'context_corrections':corrected,'source_record_count':len(registry['claims']),'all_statuses_original_statements_hashes_and_canonical_sources_unchanged':True,'proof_credit':0,'semantic_denominator_complete':False,'remaining':['Four Phase3 standalone candidates require global dedup before canonical registration.','Two unsigned context variants require generalized proof/specialization or individual resolution.','Other frozen groups and unfrozen initial text remain unresolved.'],'manual_sha256':sha(manual_path),'registry_sha256':sha(registry_path)})
print(json.dumps({'sources':len(receipts),'lines':sum(r['lines'] for r in receipts),'spans':sum(r['spans'] for r in receipts),'source_records':len(registry['claims']),'proof_credit':0}))
