#!/usr/bin/env python3
"""Register exactly the three independently read orientation source statements.

Paper review and source registration provide no kernel completion credit.
"""
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

B = Path(__file__).resolve().parents[1]
R = B.parent
T = R / 'theory_line_20261011/round4'
D = B / 'round4/source_deltas/orientation_20261013'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())


def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


control = read(R / 'research/continuous_20261012/CONTROL.json')
if control['mode'] != 'active' or any((R / 'research/continuous_20261012' / n).exists()
                                    for n in ['STOP', 'STOP.json']):
    raise SystemExit('STOP')
interface = T / 'FORMALIZATION_DELTA_ORIENTATION.md'
proof = T / 'research/BLOCK_ORIENTATION_ASSESSMENT.md'
review = T / 'review/BLOCK_ORIENTATION_MATH_REVIEW.md'
expected = {
    interface: 'af8d212e5a5c65629411ef7bae6f673460e3dad43a739dfcc3d8c291dfe641ba',
    proof: 'bca8598d4277c1a8db5bb063111a7509de8cd1707376f475716e300def1f9d73',
    T / 'research/BLOCK_ORIENTATION_PRIOR_ART.md': 'bb9762cf5460ab02132b127aeb718adefdf0c86875a21ac785d2e55d9cb6bbe4',
    T / 'FORMALIZATION_INTERFACE.md': 'c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773',
}
for line in proof.read_text().splitlines():
    m = re.match(r'\| `([^`]+)` \| `([a-f0-9]{64})` \|', line)
    if m:
        expected[R / m[1]] = m[2]
for path, h in expected.items():
    assert sha(path) == h, (str(path), h, sha(path))
expected[review] = sha(review)
files = []
for path, h in sorted(expected.items(), key=lambda x: str(x[0])):
    dest = D / 'frozen_sources' / path.relative_to(R)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        assert sha(dest) == h
    else:
        shutil.copyfile(path, dest)
    files.append({'original_path': str(path.relative_to(R)), 'sha256': h,
                  'bytes': dest.stat().st_size, 'frozen_path': str(dest.relative_to(B)),
                  'status': 'recorded_and_current_bytes_match'})
now = datetime.now(timezone.utc).isoformat()
manifest = D / 'frozen_manifest.json'
if manifest.exists():
    prior = read(manifest)
    assert prior['files'] == files
    now = prior['snapshot_utc']
else:
    write(manifest, {'schema_version': 1, 'snapshot_utc': now, 'files': files,
                     'file_count': len(files), 'bytes': sum(x['bytes'] for x in files),
                     'mismatches': [], 'earlier_manifests_unchanged': True})

r = read(B / 'audit/claim_registry.json')
checkpoint = B / 'round4/checkpoints/registered_185_before_orientation_20261013'
if not checkpoint.exists():
    assert len(r['claims']) == 185
    checkpoint.mkdir(parents=True)
    items = []
    for rel in ['audit/claim_registry.json', 'audit/DASHBOARD.md', 'audit/UNFINISHED_IDS.txt']:
        src = B / rel
        dest = checkpoint / src.name
        shutil.copyfile(src, dest)
        items.append({'original': rel, 'copy': dest.name, 'sha256': sha(dest)})
    write(checkpoint / 'checkpoint.json', {
        'created_utc': now, 'purpose': 'Immutable185-record snapshot before exact3-claim orientation addition',
        'source_records': 185, 'fully_verified_original_claims': sum(c['status'] == 'kernel_checked_faithful' for c in r['claims']),
        'source_denominator_complete': False, 'files': items})

meta = {
    'O1': {
        'title': 'Orthogonal birth orientation preserves initial clipping and old first-step state',
        'sections': [1, 2, 3], 'deps': ['F09-round4-B1'],
        'hyp': ['Finite nonempty same gradient/loss minibatch, valid labels and all old tanh-network coordinates trainable.',
                'Zero newborn incoming weights/biases and fresh moments/ages; outgoing rows sD^T with s>0, D^TD=I_k,1<=k<=C; comparison sQ^TD^T with Q orthogonal.',
                'Identical arbitrary inherited old first moments, nonnegative second moments and integer local ages;0<=beta1,beta2<1,epsilon>0,clip>0,common rate eta>=0; no extra optimizer operations.'],
        'bridges': ['Derive actual old and newborn gradients including the augmented hidden-bias row; outgoing newborn gradients vanish.',
                    'Derive complete-gradient Frobenius norm and clip equality including max(norm,1e-300) floor; do not assume clipping equality.',
                    'Derive every inherited first/second moment, age and parameter equality from actual local-age Adam recurrences, for all rates.',
                    'Derive fresh incoming Phi update and actual complete-loss derivative; cancel the common old contribution while retaining possible nonzero inherited motion.'],
        'scope': ['Same-minibatch derivative only; equal old finite-step states do not imply equal total losses or subsequent trajectories.',
                  'The coefficient alone is not either branch complete loss-decrease coefficient; stale inherited momentum can contribute adversely.',
                  'Positive epsilon is the optimizer domain; zero-epsilon score appears only as a continuous limit, with zero entries contributing zero.'],
    },
    'O2': {
        'title': 'Concrete orthonormal-output newborn-block Hessian and Taylor bound',
        'sections': [1, 5], 'deps': ['F09-round4-B1', 'F09-round4-B2', 'F09-round4-O1'],
        'hyp': ['Finite nonempty batch and fixed old logits; fixed orthonormal output columns D and common scale s>0.',
                'Actual tanh block logits z_old+sD*tanh(U^T*x_aug), vectorized incoming U; fixed initial positive alpha,epsilon and tau=epsilon/alpha.',
                'Fresh path U=-eta*Phi_tau(GQ),eta>=0; output directions and old logits frozen throughout this generic remainder path.'],
        'bridges': ['Differentiate actual CE/tanh twice and prove softmax covariance norm<=1/2.',
                    'Prove output operator norm s and each output-column range<=sqrt(2)*s, tanh derivative/range and second derivative supremum4/(3sqrt3).',
                    'Derive H_block=A_X*(s^2/2+4sqrt(2)*s/(3sqrt3)) by finite averaging, then actual Taylor remainder H_block*eta^2*||Phi||_F^2/2.'],
        'scope': ['H_block must be derived from actual network loss; it cannot be an assumed final smoothness certificate.',
                  'This fixed-old/fixed-output remainder does not control arbitrary inherited moving old networks in O1.'],
    },
    'O3': {
        'title': 'Same-subspace two-unit positive-epsilon full-Adam CE witness',
        'sections': [4, 5], 'deps': ['F09-round4-B3', 'F09-round4-O1', 'F09-round4-O2'],
        'hyp': ['Exact B3 three-class/three-example batch, signed input columns -6q1,-3q2 and valid initialized old zero-input/class-constant-output network with fresh state.',
                'Two newborn units, D=[q1,q2],scale1 and Q=1/sqrt2*[[1,-1],[1,1]]; identical full width, output subspace and source scale.',
                'Actual epsilon1e-8,clip5,eta.003 and source Adam conventions; all old updates vanish in this constructed initialization.'],
        'bridges': ['Derive actual residual matrix, M, old-gradient-zero conditions, source scale and the two-dimensional SVD span; no saved-state occurrence assumed.',
                    'Derive G rows(2,0),(0,1),(0,0),rotated GQ and equal complete norm sqrt5<5.',
                    'Prove exact coefficient formulas and strict rotation advantage for every finite tau>=0, using continuous extension only at zero.',
                    'At positive source epsilon derive gap>1.24, A_X=16,H_block<26, update squared norms<=2and<=4; conclude actual full-step CE difference>1.24*.003-78*.003^2=.003018.'],
        'scope': ['Exactly a two-unit admissible initialized CE example; no actual4/5/8unit, saved-run, later-refit, gate or performance adoption claim.',
                  'It is a real-arithmetic analytic witness, not numerical evidence, and does not refute the SVD squared-Frobenius objective.'],
    },
}
lines = interface.read_text().splitlines(keepends=True)
plines = proof.read_text().splitlines(keepends=True)
headers = {int(m[1]): i for i, line in enumerate(plines, 1) if (m := re.match(r'## (\d+)\.', line))}
existing = {c['id']: c for c in r['claims']}
records = []
for local, m in meta.items():
    stable = 'R04-' + local
    cid = 'F09-round4-' + local
    start = next(i for i, line in enumerate(lines, 1) if line.startswith('## ' + stable + ':'))
    end = next((i for i in range(start + 1, len(lines) + 1) if lines[i - 1].startswith('## ')), len(lines) + 1) - 1
    statement = ''.join(lines[start - 1:end])
    src = {'path': str(interface.relative_to(R)), 'line_start': start, 'line_end': end,
           'sha256': sha(interface), 'anchor': stable}
    passages = []
    for sec in m['sections']:
        ps = headers[sec]
        pe = next((i for i in range(ps + 1, len(plines) + 1) if plines[i - 1].startswith('## ')), len(plines) + 1) - 1
        passages.append({'section': sec, 'line_start': ps, 'line_end': pe,
                         'verbatim': ''.join(plines[ps - 1:pe])})
    c = {'id': cid, 'source_stable_id': stable, 'family': 'F09', 'title': m['title'],
         'kind': 'unnumbered_mathematical_claim', 'original_statement': statement,
         'statement_sha256': hashlib.sha256(statement.encode()).hexdigest(), 'canonical_source': src,
         'source_occurrences': [{**src, 'mapping': 'complete_reviewed_interface_statement'}],
         'definitions': {'status': 'full_canonical_assessment_and_context_read_not_formalized',
                         'source_path': str(proof.relative_to(R)), 'context_section': 1,
                         'previous_interface': 'theory_line_20261011/round4/FORMALIZATION_INTERFACE.md'},
         'hypotheses': {'status': 'independently_read_complete_interface_domain', 'items': m['hyp'], 'additional_preceding_hypotheses_possible': False},
         'conclusion': {'status': 'exact_interface_passage_with_read_scope', 'text': statement},
         'quantifier_order': {'status': 'source_reviewed_formal_signature_pending',
                              'text': 'Explicit initialized-network witness, with universal finite-tau score comparison.' if local == 'O3' else 'Universal over the stated finite model and optimizer domains; full old motion in O1 and frozen-old path in O2 must remain distinct.'},
         'dependencies': {'status': 'human_reviewed_mathematical_dependency_routes', 'source_labels': [stable],
                          'claim_ids': m['deps'], 'unresolved_labels': [], 'required_model_bridges': m['bridges'],
                          'code_context_ids': ['F10-code-gradients', 'F10-code-adam', 'F10-code-grow']},
         'source_proof': {'path': str(proof.relative_to(R)), 'sha256': sha(proof), 'sections': passages,
                          'independent_math_review': str(review.relative_to(R)), 'review_sha256': sha(review),
                          'mathematical_status': 'paper_proved_and_separately_reviewed', 'kernel_status': 'pending'},
         'provenance_status': 'round4_versioned_orientation_interface_delta', 'status': 'unformalized_source_statement',
         'lean': {'module': None, 'declaration': None, 'compilation_status': 'not_attempted', 'axiom_status': 'not_audited', 'transitive_axioms': None},
         'fidelity': {'status': 'complete_source_domain_read_formal_fidelity_pending', 'reviewer': 'corpus_registry', 'findings': m['scope']},
         'paper': {'section': None, 'label': None, 'status': 'unmapped'},
         'blocker': 'Actual gradient, clipping, inherited/fresh Adam, derivative and required Hessian/finite-witness bridges remain kernel-pending.',
         'supersedes': [], 'superseded_by': [], 'notes': m['scope'] + ['Paper mathematical review and separately exposed-state numerical checks do not supply kernel evidence.', 'No all-time tanh gauge, new learning guarantee, orientation optimizer or novelty claim is registered.'],
         'registry_delta': str((D / 'claims.json').relative_to(B)),
         'dedup_review': {'status': 'human_reviewed_against_existing185_records',
                         'finding': 'O1 adds exact inherited-old-state cancellation from equal complete clipping under block rotation; O2 is the distinct orthonormal-block remainder; O3 fixes the full two-dimensional outgoing subspace, unlike the one-unit B3 comparison. Component overlap does not identify their full original statements.'}}
    if cid in existing:
        assert existing[cid]['statement_sha256'] == c['statement_sha256']
    else:
        r['claims'].append(c)
    records.append(c)
write(D / 'claims.json', {'schema_version': 1, 'snapshot_utc': now, 'delta_id': 'R04-T01-M010',
                         'previous_source_count': 185, 'new_source_claim_count': 3,
                         'canonical_aliases': [c['id'] for c in records], 'claims': records,
                         'kernel_status_all': 'pending', 'semantic_denominator_complete': False})
r['source_claim_deltas'] = [d for d in r.get('source_claim_deltas', []) if d['id'] != 'R04-T01-M010'] + [{
    'id': 'R04-T01-M010', 'path': str((D / 'claims.json').relative_to(B)), 'sha256': sha(D / 'claims.json'),
    'frozen_manifest': str(manifest.relative_to(B)), 'snapshot_utc': now, 'source_records_added': 3,
    'source_record_ids': [c['id'] for c in records], 'paper_review_not_kernel': True,
    'prior185_checkpoint': str(checkpoint.relative_to(B))}]
r['latest_registered_source_cutoff_utc'] = now
write(B / 'audit/claim_registry.json', r)
print(json.dumps({'source_records': len(r['claims']), 'delta_claims': 3, 'frozen_files': len(files),
                  'frozen_bytes': sum(f['bytes'] for f in files), 'mismatches': 0}))
