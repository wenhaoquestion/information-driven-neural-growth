"""F14 independent source-only semantic intake. Never edits canonical files."""
from pathlib import Path
import collections
import hashlib
import json
import re
import time
from datetime import datetime, timezone

START = time.monotonic()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
ROUND = ROOT / 'formal_verification_20261011/round4'
F13 = ROUND / 'complete_F13'
CORPUS = F13 / 'corpus'

def load(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def object_sha(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def write(name, x):
    (OUT / name).write_text(json.dumps(x, indent=2, ensure_ascii=False) + '\n')

control = load(ROOT / 'research/continuous_20261012/CONTROL.json')
assert control['mode'] == 'active'
assert not (ROOT / 'research/continuous_20261012/STOP.json').exists()
assert any(w['role'] == 'formal' and w['task_id'] == 'R04-F14-DG3-RECOVERY01'
           and w['thread_id'] == '01a162e0-859c-7f10-8c1f-79677b26caab' for w in control['workers'])
checks = {'live_control_and_stop': True}

def check(name, value):
    checks[name] = bool(value)

staged = load(CORPUS / 'STAGED_MANUAL_SOURCES.json')
baseline = load(CORPUS / 'BASELINE_BINDINGS.json')
oldreview = load(F13 / 'review/SEMANTIC_REVIEW.json')
manifest = load(CORPUS / 'MANIFEST.json')
for m in manifest['files']:
    p = CORPUS / m['path']
    check('frozen_member:' + m['path'], p.stat().st_size == m['bytes'] and sha(p) == m['sha256'])
for rel, expected in oldreview['artifact_bindings'].items():
    check('oldreview_binding:' + rel, sha(F13 / rel) == expected)
canonical = {n: load(ROUND / n) for n in ['manual_semantic_reviews.json', 'source_semantic_inventory.json',
             'source_dependency_graph.json', 'corpus_coverage.json', 'audit_progress.json']}
before_hashes = {n: sha(ROUND / n) for n in canonical}
for n, expected in oldreview['baseline_canonical_bindings'].items():
    check('accepted_baseline_bytes:' + n, before_hashes[n] == expected)
manual = canonical['manual_semantic_reviews.json']
inventory = canonical['source_semantic_inventory.json']
coverage = canonical['corpus_coverage.json']
progress = canonical['audit_progress.json']
check('old101_manual_objects', manual['sources'] == baseline['old_manual_source_objects'] and len(manual['sources']) == 101)
check('old101_inventory_objects', inventory['sources'] == baseline['old_inventory_source_objects'] and len(inventory['sources']) == 101)
accepted = [progress[k] for k in ['frozen_groups_fully_read_in_round4', 'frozen_path_copies_covered_in_round4', 'frozen_source_lines_read_in_round4']]
check('accepted_101_147_24296', accepted == [101, 147, 24296])

old_ids = {s['id'] for src in manual['sources'] for s in src['segments'] if 'id' in s}
new_segments = [s for src in staged['sources'] for s in src['segments']]
new_ids = [s['id'] for s in new_segments]
check('new50_ids_no_collision', len(new_ids) == len(set(new_ids)) == 50 and not old_ids.intersection(new_ids))
registry = load(ROOT / 'formal_verification_20261011/audit/claim_registry.json')
allowed_ids = old_ids | set(new_ids) | set(manual['external_dependency_nodes']) | {c['id'] for c in registry['claims']}
check('all_dependencies_resolve', all(x in allowed_ids for seg in new_segments for x in seg['dependencies'] + seg['parent_claim_ids']))
table_details = []
new_edges = []
new_inventory_sources = []
for src in staged['sources']:
    p = CORPUS / 'sources' / src['path']
    raw = p.read_bytes()
    lines = raw.splitlines(keepends=True)
    check('source_bytes:' + src['path'], sha(p) == src['sha256'] == sha(ROOT / src['path']))
    check('frozen_canonical_bytes:' + src['path'], sha(ROOT / 'formal_verification_20261011/audit/frozen_sources' / src['path']) == src['sha256'])
    occupied = []
    rows = []
    invsrc = json.loads(json.dumps(src))
    for seg in invsrc['segments']:
        lo, hi = seg['lines']
        passage = b''.join(lines[lo-1:hi])
        occupied += range(lo, hi+1)
        check('passage:' + seg['id'], passage.decode() == seg['original_passage'] and hashlib.sha256(passage).hexdigest() == seg['passage_sha256'])
        if 'empirical_cells_verbatim' in seg:
            actual = seg['original_passage'].strip().removesuffix('\\\\').strip().split('&')
            check('cells:' + seg['id'], [x.strip() for x in actual] == seg['empirical_cells_verbatim'])
            rows.append(seg['empirical_cells_verbatim'])
        loc = {'path': src['path'], 'sha256': src['sha256'], 'frozen_path': 'audit/frozen_sources/' + src['path'], 'line_start': lo, 'line_end': hi}
        seg.update(source=loc, exact_byte_occurrences=[x['path'] for x in src['exact_byte_paths']], review_status='source_passage_and_context_read_not_kernel_proof', formal_status='not_reviewed_against_lean', lean_mapping=[], paper_mapping=[], lean_disposition='No new proof credit from semantic inventory.', paper_disposition='Existing paper unchanged; no new editorial mapping asserted.')
        new_edges += [{'dependent': seg['id'], 'prerequisite': dep, 'relation': 'source_proof_uses_or_parent_component', 'source': loc} for dep in seg['dependencies']]
    check('complete_once:' + src['path'], occupied == list(range(1, len(lines)+1)) and len(lines) == src['line_count'])
    match = [g for g in coverage['frozen_groups'] if g['sha256'] == src['sha256']]
    check('pending_single_group:' + src['path'], len(match) == 1 and match[0]['status'] == 'pending_individual_pass' and match[0]['paths'] == [src['path']])
    check('zero_credit:' + src['path'], src['source_record_credit'] == src['proof_credit'] == 0)
    numeric = [x for row in rows for x in row if re.search(r'\d', x)]
    table_details.append({'path': src['path'], 'rows': len(rows), 'cells': sum(map(len, rows)), 'numeric_cells': len(numeric), 'numeric_values': sum(len(re.findall(r'[+-]?\d+(?:\.\d+)?', x)) for x in numeric)})
    new_inventory_sources.append(invsrc)
check('table_totals_37_213_148_208', [sum(x[k] for x in table_details) for k in ['rows', 'cells', 'numeric_cells', 'numeric_values']] == [37, 213, 148, 208])

line_account = load(CORPUS / 'LINE_ACCOUNTING.json')
root_ledger = load(F13 / 'SOURCE_READ_LEDGER.json')
seen = set()
for src in line_account['unique_source_spans']:
    p = CORPUS / 'sources' / src['path']
    lo, hi = src['lines']
    check('source_span:' + src['path'], sha(p) == src['source_sha256'] == sha(ROOT / src['path']) and len(p.read_bytes().splitlines()) == hi and lo == 1)
    seen.update((src['path'], i) for i in range(lo, hi+1))
check('semantic_unique616', len(seen) == 616)
root_seen = set()
for src in root_ledger['source_code_reads']:
    check('root_source:' + src['path'], sha(ROOT / src['path']) == src['sha256'] and len(set(src['unique_lines'])) == src['charged_unique_lines'])
    root_seen.update((src['path'], i) for i in src['unique_lines'])
check('root211_disjoint827', len(root_seen) == 211 and not seen.intersection(root_seen) and len(seen | root_seen) == 827)
for src in staged['generated_table_provenance']['sources']:
    raw = (CORPUS / 'sources' / src['path']).read_bytes()
    check('generator_full_passage:' + src['path'], raw.decode() == src['original_passage'] and hashlib.sha256(raw).hexdigest() == src['passage_sha256'])
for parent in staged['existing_parent_context']:
    old = next(x for x in manual['sources'] if x['path'] == parent['path'])
    check('parent_context:' + parent['path'], parent['sha256'] == old['sha256'] and all(x in old['segments'] for x in parent['segments']))
queue = load(CORPUS / 'ORIENTATION_INTAKE_QUEUE.json')
check('orientation_queue_exact', queue == staged['orientation_intake_queue'])
check('orientation_pending_zero_credit', not queue['full_package_semantic_review_complete'] and not queue['global_semantic_dedup_complete'] and queue['source_record_credit'] == queue['proof_credit'] == queue['frozen_corpus_fullread_group_credit'] == 0)
check('uniform_pending', all(not x['global_dedup_complete'] for x in staged['standalone_candidate_obligations']))
check('no_new_originals_or_proofs', staged['recommended_immediate_new_canonical_records'] == [] and staged['source_record_credit_applied'] == staged['proof_credit_applied'] == 0)
check('proposal104_150_24355', staged['proposed_totals_after_intake'] == {'full_read_groups': 104, 'full_read_paths': 150, 'full_read_lines': 24355})
check('pending36_unfrozen809', sum(g['status'] == 'pending_individual_pass' for g in coverage['frozen_groups']) - 3 == 36 and len(coverage['unfrozen_initial_text_files']) == 809)
check('denominator_incomplete', all(not x['semantic_denominator_complete'] for x in [staged, inventory, coverage, progress]))
check('canonical_unchanged', all(sha(ROUND / n) == v for n, v in before_hashes.items()))
check('stop_still_absent', not (ROOT / 'research/continuous_20261012/STOP.json').exists())

write('INTEGRATION_APPEND.json', {'source_package': str(CORPUS.relative_to(ROOT)), 'staged_manual_sha256': sha(CORPUS / 'STAGED_MANUAL_SOURCES.json'), 'inventory_source_append': new_inventory_sources, 'staged_obligation_append': [seg for src in new_inventory_sources for seg in src['segments']], 'dependency_edge_append': new_edges, 'baseline_hashes': before_hashes, 'semantic_only_credit': {'registered_originals': 0, 'proofs': 0}})
write('REVIEW.json', {'task': 'R04-F14-DG3-RECOVERY01', 'reviewer': '/root/semantic_intake', 'at_utc': datetime.now(timezone.utc).isoformat(), 'scope': 'Independent static semantic intake; no Lean build, training, numerical reproduction, canonical edits, or new original/proof credit.', 'passed': all(checks.values()), 'checks': checks, 'failed_checks': [k for k,v in checks.items() if not v], 'baseline_hashes': before_hashes, 'table_details': table_details, 'accepted_semantic_counts': accepted, 'proposed_semantic_counts': [104,150,24355], 'source_read_accounting': {'F13_total': 827, 'tables_inventory_increment': 59, 'generator_source': 248, 'orientation_source': 309, 'root_source': 211, 'F14_additional_unique_scientific_source_credit': 0}, 'new_dependency_edges': len(new_edges), 'new_staged_segments': len(new_segments), 'semantic_denominator_complete': False, 'pending_frozen_groups_after_intake': 36, 'unfrozen_indexed_files_unresolved': 809, 'next_unread': staged['live_priority_replacement']['next_precise_unread_boundary'], 'limitations': ['F14 semantic publication requires successful fresh DG3 validation, strict checks, independent fidelity and canonical-delta review under RESUME06.', 'OP1-OP4 and uniform-objective candidate remain pending independent source/dependency/global semantic dedup.', 'The 827-line ledger is a historical charged reading boundary, not 827 new manuscript inventory lines.', 'No original/proof count promotion is justified by this semantic review.', 'Old source-object values and historical F13 failed receipt/unknown exit/cost must remain unchanged.'], 'verification_elapsed_seconds': time.monotonic() - START})
print(json.dumps({'passed': all(checks.values()), 'checks': len(checks), 'failed': [k for k,v in checks.items() if not v], 'append_segments': len(new_segments), 'append_edges': len(new_edges), 'seconds': time.monotonic()-START}))
