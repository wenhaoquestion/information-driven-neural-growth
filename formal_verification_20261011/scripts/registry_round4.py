#!/usr/bin/env python3
"""Render reviewed semantic source inventory; no extraction heuristic closes coverage.

Manual range annotations are input. The renderer verifies frozen file identities,
exact line coverage and references, materializes original passages, and propagates
reviews only to byte-identical frozen copies. It never alters the accepted registry.
"""
import collections
from registry_semantic_dispositions import enrich
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
R4 = BASE / 'round4'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_text())


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def main():
    control = load(ROOT / 'research/continuous_20261012/CONTROL.json')
    if any((ROOT / 'research/continuous_20261012' / name).exists() for name in ['STOP','STOP.json']) or control['mode'] != 'active':
        raise SystemExit('Continuous mandate stopped; no outputs changed.')
    now = datetime.now(timezone.utc).isoformat()
    registry = load(BASE / 'audit/claim_registry.json')
    baseline_ids = {c['id'] for c in registry['claims']}
    manifest = load(BASE / 'audit/frozen_source_manifest.json')
    baseline_frozen_paths = len(manifest['files'])
    baseline_frozen_hashes = {f['sha256'] for f in manifest['files']}
    auxiliary_manifest = R4 / 'frozen_auxiliary_manifest.json'
    if auxiliary_manifest.exists():
        manifest['files'] = manifest['files'] + load(auxiliary_manifest)['files']
    assert len({f['original_path'] for f in manifest['files']}) == len(manifest['files'])
    by_path = {f['original_path']: f for f in manifest['files']}
    groups = collections.defaultdict(list)
    for f in manifest['files']:
        groups[f['sha256']].append(f)
    manual = load(R4 / 'manual_semantic_reviews.json')
    reviews, obligations, reviewed_hashes, ids = [], [], {}, set()
    for review in manual['sources']:
        source = by_path[review['path']]
        raw = (BASE / source['frozen_path']).read_bytes()
        assert digest(raw) == review['sha256'] == source['sha256'], review['path']
        lines = raw.decode().splitlines(keepends=True)
        covered = []
        segments = []
        for segment in review['segments']:
            s = dict(segment)
            start, end = s['lines']
            assert 1 <= start <= end <= len(lines), s
            covered.extend(range(start, end + 1))
            text = ''.join(lines[start-1:end])
            s['original_passage'] = text
            s['passage_sha256'] = digest(text.encode())
            if s.get('id'):
                assert s['id'] not in ids, s['id']
                ids.add(s['id'])
                s['source'] = {'path': review['path'], 'sha256': source['sha256'],
                    'frozen_path': source['frozen_path'], 'line_start': start, 'line_end': end}
                s['exact_byte_occurrences'] = [f['original_path'] for f in groups[source['sha256']]]
                s['review_status'] = 'source_passage_and_context_read_not_kernel_proof'
                s.setdefault('formal_status', 'not_reviewed_against_lean')
                s.setdefault('lean_mapping', [])
                s.setdefault('paper_mapping', [])
                obligations.append(s)
            segments.append(s)
        assert covered == list(range(1, len(lines)+1)), ('noncontiguous coverage', review['path'])
        full = {**review, 'segments': segments, 'line_count': len(lines),
                'full_file_semantic_inventory_pass': True,
                'mathematical_correctness_certified': False,
                'exact_byte_copy_paths': [f['original_path'] for f in groups[source['sha256']]]}
        reviews.append(full)
        assert source['sha256'] not in reviewed_hashes
        reviewed_hashes[source['sha256']] = full
    enrich(BASE, obligations, registry)
    allowed = ids | baseline_ids | set(manual.get('external_dependency_nodes', {}))
    for item in obligations:
        for ref in item.get('dependencies', []) + item.get('parent_claim_ids', []):
            assert ref in allowed, (item['id'], ref)
    candidate_files = ['candidate_inventory.jsonl',
        'candidate_inventory_source_snapshot_delta_20261011T195112454221Z.jsonl']
    candidates = []
    for filename in candidate_files:
        for line in (BASE / 'audit' / filename).read_text().splitlines():
            c = json.loads(line)
            c['inventory_file'] = filename
            review = reviewed_hashes.get(c['sha256'])
            if review:
                matches = [s for s in review['segments'] if s['lines'][0] <= c['line_start']
                           and c['line_end'] <= s['lines'][1]]
                overlaps = [s for s in review['segments'] if s['lines'][0] <= c['line_end']
                            and c['line_start'] <= s['lines'][1]]
                assert matches or overlaps, c
                relevant = matches or overlaps
                c['semantic_disposition'] = {
                    'status': 'individually_covered_by_read_passage',
                    'reviewed_canonical_path': review['path'],
                    'segment_ids': [s.get('id') for s in relevant],
                    'classifications': [s['classification'] for s in relevant],
                    'propagation': 'exact_full_file_sha256_identity_only'}
            else:
                c['semantic_disposition'] = {'status': 'pending_full_context_adjudication'}
            candidates.append(c)
    coverage = []
    for h, fs in groups.items():
        reviewed = reviewed_hashes.get(h)
        coverage.append({'sha256': h, 'paths': [f['original_path'] for f in fs],
                         'bytes': fs[0]['bytes'],
                         'status': 'full_file_inventory_pass' if reviewed else 'pending_individual_pass',
                         'reviewed_path': reviewed['path'] if reviewed else None})
    initial = load(BASE / 'audit/source_snapshot_initial.json')
    text_ext = {'.tex', '.md', '.py', '.bib', '.sh', '.txt'}
    initial_text = [f for f in initial['files'] if Path(f['path']).suffix in text_ext]
    unfrozen = [f for f in initial_text if f['sha256'] not in groups]
    pending_priority = [p for p in manual['next_priority_paths']
                        if p not in by_path or by_path[p]['sha256'] not in reviewed_hashes]
    staged_counts = dict(collections.Counter(o['classification'] for o in obligations))
    inventory = {'schema_version': 1, 'generated_utc': now,
        'accepted_registry_path': 'checkpoints/accepted_20261011/audit/claim_registry.json',
        'accepted_source_record_count': 179,
        'policy': 'Source proof components do not add completed parent claims. Staged standalone assertions await global semantic dedup; no denominator closure is inferred from candidate coverage.',
        'semantic_denominator_complete': False, 'sources': reviews,
        'external_dependency_nodes': manual.get('external_dependency_nodes', {}),
        'staged_obligations': obligations, 'staged_counts': staged_counts}
    save(R4 / 'source_semantic_inventory.json', inventory)
    save(R4 / 'corpus_coverage.json', {'generated_utc': now,
        'frozen_groups': coverage, 'unfrozen_initial_text_files': unfrozen,
        'unfrozen_note': 'Not silently excluded. Matching current bytes may be captured in a new versioned freeze before review. Consequentiality and semantic duplication are unresolved.',
        'semantic_denominator_complete': False})
    with (R4 / 'candidate_adjudications.jsonl').open('w') as out:
        for c in candidates:
            out.write(json.dumps(c, ensure_ascii=False) + '\n')
    edges = []
    for o in obligations:
        for d in o.get('dependencies', []):
            edges.append({'dependent': o['id'], 'prerequisite': d, 'relation': 'source_proof_uses',
                          'source': o['source']})
        for p in o.get('parent_claim_ids', []):
            edges.append({'dependent': p, 'prerequisite': o['id'],
                          'relation': 'source_proof_component' if o['classification']=='derived_source_obligation' else 'context_or_scope_link',
                          'source': o['source']})
    save(R4 / 'source_dependency_graph.json', {'edges': edges,
        'scope': 'Human-read mathematical dependency and context links for reviewed passages only. Neither a complete project graph nor the compiler proof graph.',
        'external_nodes': manual.get('external_dependency_nodes', {})})
    n_done = sum(c['semantic_disposition']['status']=='individually_covered_by_read_passage' for c in candidates)
    progress = {'schema_version': 1, 'updated_utc': now, 'task': 'R04-F01 semantic source audit',
        'control_checked': {'mode': control['mode'], 'updated_at_utc': control['updated_at_utc'], 'stop_absent': True},
        'accepted_baseline': {'source_records': 179, 'fully_verified_original_claims': 4,
            'checked_refutations': 1, 'unfinished': 174, 'auxiliary_declarations': 134,
            'checkpoint': 'checkpoints/accepted_20261011', 'counts_are_historical_checkpoint': True},
        'current_registered_checkpoint': {
            'source_records': len(registry['claims']),
            'fully_verified_original_claims': sum(c['status']=='kernel_checked_faithful' for c in registry['claims']),
            'checked_refutations': sum(c['status']=='refuted_original_with_checked_counterexample' for c in registry['claims']),
            'unfinished': sum(c['status'] not in ['kernel_checked_faithful','refuted_original_with_checked_counterexample'] for c in registry['claims']),
            'auxiliary_declarations': len(registry.get('auxiliary_declarations',[])),
            'source_deltas': registry.get('source_claim_deltas',[]),
            'independent_fidelity_reviews': 'round4/independent_fidelity_reviews.json'},
        'semantic_denominator_complete': False,
        'initial_candidates': 5175, 'final_cutoff_delta_candidates': 429,
        'candidate_occurrences_reviewed': n_done, 'candidate_occurrences_pending': len(candidates)-n_done,
        'frozen_path_count': len(manifest['files']), 'frozen_exact_byte_groups': len(groups),
        'accepted_baseline_frozen_paths': baseline_frozen_paths,
        'accepted_baseline_frozen_groups': len(baseline_frozen_hashes),
        'accepted_baseline_groups_reviewed': sum(h in reviewed_hashes for h in baseline_frozen_hashes),
        'auxiliary_source_freezes_added': len(manifest['files']) - baseline_frozen_paths,
        'frozen_groups_fully_read_in_round4': len(reviews),
        'frozen_path_copies_covered_in_round4': sum(len(r['exact_byte_copy_paths']) for r in reviews),
        'frozen_source_lines_read_in_round4': sum(r['line_count'] for r in reviews),
        'pending_frozen_exact_byte_groups': len(groups)-len(reviews),
        'initial_text_files_outside_frozen_byte_groups': len(unfrozen),
        'staged_obligations': staged_counts, 'next_unresolved_sources': pending_priority,
        'standalone_adjudications': {'path': 'round4/standalone_adjudications.json',
            'count': len(load(R4 / 'standalone_adjudications.json')['adjudications']),
            'registered_pending_delta': 'round4/source_deltas/semantic_20261013_v1/MANIFEST.json'},
        'additional_recent_source_obligations': 'round4/additional_source_obligations.json',
        'latest_experiment_evidence_inventory': 'round4/landsat_final_evidence_inventory.json',
        'semantic_duplicate_review': 'round4/endpoint_theorem_duplicate_review.json',
        'next_task': manual['next_task'], 'audit_corrections': manual.get('audit_corrections', []),
        'limits': ['Initial/delta candidate extraction is only a search aid; ordinary prose and unlisted code surfaces remain in scope.',
            'A full-file inventory pass records assertions and scope; it does not independently prove them.',
            'Only exact full-file byte duplicates inherit coverage. Semantically similar snapshots still require adjudication.',
            'New round4 changing theory/experiment inputs require a separately versioned delta after stabilization.']}
    progress['source_clarification_deltas'] = registry.get('source_clarification_deltas', [])
    progress['prepared_source_delta_packages'] = [
        {'manifest': str(p.relative_to(BASE)), 'sha256': digest(p.read_bytes()),
         'applied': (p.parent / 'APPLICATION_RECEIPT.json').exists()}
        for p in sorted((R4 / 'source_deltas').glob('*/MANIFEST.json'))]
    if (R4 / 'HB05_RECOVERY_STATUS.json').exists():
        progress['hb05_recovery_receipt'] = 'round4/HB05_RECOVERY_STATUS.json'
    save(R4 / 'audit_progress.json', progress)
    lines = ['# Round4 semantic inventory checkpoint', '',
        f"Reviewed {len(reviews)} of {len(groups)} frozen byte-distinct sources ({progress['frozen_path_copies_covered_in_round4']} of {len(manifest['files'])} path copies; {progress['frozen_source_lines_read_in_round4']} distinct source lines). The accepted freeze remains {baseline_frozen_paths} paths; new auxiliary copies have a separate manifest.",
        f"Classified {n_done} of 5604 initial/final-delta candidate occurrences by their full source context. The semantic denominator remains incomplete.", '',
        'The accepted baseline stays 179 source records: 4 fully proved, 1 checked refutation, 174 unfinished. New source obligations below are staged; they do not count as newly completed original claims.', '',
        f"Current registered checkpoint: {progress['current_registered_checkpoint']['source_records']} records, {progress['current_registered_checkpoint']['fully_verified_original_claims']} complete source proofs, {progress['current_registered_checkpoint']['checked_refutations']} checked refutation, {progress['current_registered_checkpoint']['unfinished']} unfinished; {progress['current_registered_checkpoint']['auxiliary_declarations']} auxiliary declarations. Versioned Round 4 deltas are separate from the initial candidate coverage figures above.", '',
        '| Passage | Classification | Source lines |', '|---|---|---|']
    for o in obligations:
        lines.append(f"| {o['id']}: {o['title']} | {o['classification']} | {o['source']['path']}:{o['source']['line_start']}–{o['source']['line_end']} |")
    lines += ['', 'Next unresolved sources:', ''] + [f'- {p}' for p in pending_priority]
    lines += ['', 'Audit corrections:', ''] + [f'- {x}' for x in manual.get('audit_corrections', [])]
    (R4 / 'AUDIT_PROGRESS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({k: progress[k] for k in ['frozen_groups_fully_read_in_round4',
        'frozen_path_copies_covered_in_round4', 'candidate_occurrences_reviewed', 'staged_obligations']}))


if __name__ == '__main__':
    main()
