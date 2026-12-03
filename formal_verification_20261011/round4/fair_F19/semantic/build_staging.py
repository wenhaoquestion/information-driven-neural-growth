"""Deterministic source-only staging; never edits canonical audit or manuscript."""
from pathlib import Path
import hashlib
import json
import time

started = time.monotonic()
root = Path(__file__).resolve().parents[4]
out = Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()
def put(name, obj):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

paths = [
    ('target', 'phase9/research_20261007/research/adversarial/coordinate_obstructions.tex', [[1, 214]]),
    ('parent', 'phase9/research_20261007/manuscript/coordinate_obstructions.tex', [[1, 313]]),
    ('definitions', 'phase9/research_20261007/manuscript/phase9_weighted_quartet.tex', [[161, 310]]),
]
bindings = []
for name, rel, ranges in paths:
    data = (root / rel).read_bytes()
    lines = data.decode().splitlines(keepends=True)
    snapshot = name + '_source.tex'
    (out / snapshot).write_bytes(data)
    passages = []
    for a, b in ranges:
        text = ''.join(lines[a - 1:b])
        assert len(lines[a - 1:b]) == b-a+1
        passages.append({'lines': [a,b], 'sha256': sha(text.encode()), 'text': text})
    bindings.append({'role': name, 'path': rel, 'sha256': sha(data), 'total_lines': len(lines),
                     'snapshot': snapshot, 'read_ranges': ranges, 'read_passages': passages,
                     'whole_file_copied_is_not_whole_file_review': name == 'definitions'})
assert bindings[0]['sha256'] == '2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e'
assert bindings[0]['total_lines'] == 214
assert bindings[1]['sha256'] == '4c413c7b7ce150d61f7c949f4e05cbbf21c6c140fb2b002052db1642fad8ba36'
frozen = root / 'formal_verification_20261011/audit/frozen_sources' / paths[0][1]
assert sha(frozen.read_bytes()) == bindings[0]['sha256']
put('SOURCE_BINDINGS.json', {'bindings': bindings, 'target_matches_existing_frozen_source': True})

segments = [
    ([1,24], 'scope_and_oriented_envelopes',
     'Nonzero g>=0 polynomial on [0,1]; phi double derivative g, h integral sqrt(g). Bminus=Bphi(0,1)=integral t*g; Bplus=Bphi(1,0)=integral (1-t)*g. Every ratio uses the same g and distinct endpoints.',
     'Positive h distance and oriented divergence on nondegenerate intervals; degree-uniform suprema are different from a single generator or source.'),
    ([26,55], 'inverse_logarithmic_obstruction',
     'Integer m>=2; q=sum(1-t)^j, q(0)=m, g=q^2 strictly positive of degree 2m-2. A=Hm and Bminus=2Hm-H2m, hence A^2/Bminus~log(m).',
     'Finite geometric-sum integration supplies exact harmonic identity. m=floor(r/2)+1 covers sufficiently large degree-at-most envelopes; parent uniform upper estimate is needed for Theta(log(r+2)); small degrees use finite adjustments.'),
    ([57,111], 'forward_quadratic_obstruction',
     'Fm=(1-Tm(1-2t))/(2m^2*t), continued by Fm(0)=1, degree m-1; g=Fm^4. Sine identity gives 0<=Fm<=min(1,1/(m^2*t)). A<=2/m^2 and Bplus>=1/(8192*m^2), so Bplus/A^2>=m^2/32768.',
     'Near-zero sine bound is restricted to t<=1/(16*m^2). Strict-positive variant Fm^4+m^-8 gives denominator A<=3/m^2 and lower ratio m^2/73728. Positive scaling preserves the ratio. Theta((r+1)^2) additionally uses the parent upper estimate.'),
    ([113,165], 'simultaneous_same_generator_obstruction',
     'Gm=m^4*Fm^4+q_m(1-t)^2 is strictly positive of degree 4m-4. Left coordinate length<3 and Bphi(1/2,0)>=m^2/16384; right length>=Hm-log2 and Bphi(1,1/2)<=Hm+2/m^4.',
     'Both inequalities belong to one generator; product of forward-left and inverse-right ratios is Omega(m^2 log m). Positive leading term prevents degree cancellation. This does not yet assert any hierarchy lower bound.'),
    ([167,195], 'same_source_partition_transfer',
     'Three locations 0,1/2,1 with normalized masses proportional to 1,eta,eta^2. For fixed m choose eta>0 sufficiently small. Two-point Jensen gap/(a*eta) tends to Bphi(y,x), coordinate variance/(a*eta) tends to |h(y)-h(x)|^2.',
     'Differentiate at eta=0 with fixed generator; exact weighted variance handles the other limit. Normalization cancels in quotients. Two specific partitions force every valid all-partition pair c,C to have C/c=Omega(m^2 log m). Eta may depend on m; there is no uniform positive minimum mass.'),
    ([197,201], 'three_state_hierarchy_price_one',
     'Choose the capacity-two deterministic flat optimum, extending to one cell at capacity one and singleton cells at capacity three. Both deterministic and stochastic all-capacity prices are exactly one.',
     'Finite partitions attain the flat optimum. Nested extension supplies an upper bound of one; strict convexity and three positive distinct states give positive nontrivial optima and lower bound one. Stochastic flat equality follows from random-table conditional Jensen in main169-259; zero endpoint is interpreted by the cost inequality in main263-271.'),
    ([204,214], 'exact_non_hierarchy_scope',
     'The particular coordinate h=integral sqrt(g) has sharp degree-uniform factors and a sharp Omega(r^2 log r) all-partition distortion even after fixing a generator and source.',
     'Does not exclude extra structure or a different coordinate, and does not prove a growing hierarchy lower bound or necessity of a logarithm in a general hierarchy upper bound.'),
]
records=[]
for i,(interval,kind,statement,review) in enumerate(segments,1):
    records.append({'id': f'STAGED-F19-COORD-{i:02d}', 'source_lines': interval,
                    'kind': kind, 'statement_and_hypotheses': statement, 'manual_review': review,
                    'independent_original_credit': 0, 'kernel_checked_in_F19': False})
put('STAGED_MANUAL_REVIEW.json', {
    'task_id': 'R04-F19-FAIR-CLAIM-AUDIT01', 'reviewer': 'root_after_child_capacity_failure',
    'state': 'staged_source_and_direct_context_review_pending_coordinator_intake',
    'target_text_read_in_full': True, 'required_direct_context_read': True,
    'canonical_full_semantic_promotion': False, 'canonical_new_line_credit': 0,
    'new_original_proofs': 0, 'additional_independent_child_QA': False,
    'scope': 'Manual source-semantic review, not recursive formal dependency closure, classical attribution verification, or a new kernel proof.',
    'records': records,
    'direct_dependencies': [
        {'target': 'oriented divergence and centroid costs', 'source': paths[2][1], 'lines': [169,222], 'disposition': 'read and reviewed'},
        {'target': 'both degree-uniform upper estimates and partition comparison', 'source': paths[1][1], 'lines': [1,102], 'disposition': 'read and reviewed; invokes classical Markov inequality as stated'},
        {'target': 'stochastic versus deterministic flat optima', 'source': paths[2][1], 'lines': [233,259], 'disposition': 'read random-function-table proof; extra seed used only for proof conditioning, not exposed as predictor input'},
        {'target': 'all-capacity and zero-optimum convention', 'source': paths[2][1], 'lines': [263,271], 'disposition': 'read and reviewed'},
        {'target': 'duplicate parent obstruction and scope', 'source': paths[1][1], 'lines': [104,313], 'disposition': 'read and reviewed; no duplicate original credit'},
    ],
    'remaining_before_canonical_promotion': ['Coordinator review of this staged record and its exact line union; any later normalization must preserve duplicate source identity and add no independent-original proof.'],
    'limits': ['No full read of the definitions source is claimed.', 'Classical Markov/Chebyshev attribution is inherited, not a new literature verification.', 'No Lean, numerical model, RNG, test or scientific validator executed.'],
})
put('LINE_ACCOUNTING.json', {
    'semantic_new_line_cap': 1000,
    'target': {'read_ranges': [[1,214]], 'unique_read_lines': 214, 'previously_accepted_partial_lines': 40,
               'new_target_lines_read': 174, 'canonical_credit_added': 0},
    'parent': {'read_ranges': [[1,313]], 'unique_read_lines': 313,
               'previously_accepted_full_source_context': True, 'new_source_credit': 0},
    'definitions_context': {'read_ranges': [[161,310]], 'unique_read_lines': 150,
                            'credit_policy': 'charged in full conservatively; no claim to newly accepted coverage'},
    'total_distinct_scientific_lines_displayed_in_F19_optional_read': 677,
    'incidental_scientific_search_hit_lines_outside_read_ranges': 6,
    'conservative_lines_charged_against_new_line_cap_including_known_overlap_and_search_hits': 683,
    'known_preaccepted_overlap_lines_minimum': 353,
    'new_or_unresolved_overlap_lines_upper_bound_including_search_hits': 330,
    'canonical_full_semantics_unchanged': [107,153,24481], 'canonical_partial_lines_unchanged': 40,
    'complete_semantic_denominator': False,
    'metadata_search_hits_and_repeated_passages_do_not_add_credit': True,
})
put('COMMAND_ACCOUNTING.json', {'allocation_seconds': 120, 'charged_seconds': 120, 'threads': 1,
    'child_capacity_failures': 1, 'retries': 0, 'manual_read_and_staging_not_kernel_execution': True,
    'all_root_takeover_reads_writes_and_failed_path_discovery_covered': True,
    'staging_script_elapsed_before_final_receipt_seconds': time.monotonic()-started})
(out/'README.md').write_text('''# F19 optional semantic staging

The 214-line research coordinate-obstruction source was read in full, including the 174 lines after the F18 accepted boundary. The 313-line accepted parent and 150 lines of direct definition/flat-optimum/zero-cost context were also read. Total scientific lines in those ranges: 677. Including six incidental scientific search-hit lines outside those ranges, 683 lines are conservatively charged against the 1000-line cap.

The harmonic inverse obstruction, Chebyshev forward obstruction, simultaneous generator and three-point partition transfer were reviewed with their orientations, degrees, limits and scope. The source constructs hierarchy price one; it is not a growing hierarchy lower bound. Parent upper estimates and the stochastic flat-optimum argument were read explicitly.

This is staged evidence pending coordinator intake. No canonical inventory, registry, proof count, manuscript or PDF changed. Accepted full coverage remains 107 groups / 153 paths / 24481 lines plus the existing 40-line partial boundary. No new original proof or full-semantic credit is claimed. A full snapshot of the definitions source is stored for byte binding, but only lines 161–310 were read in this task.
''')
print(json.dumps({'staged': True, 'scientific_lines_conservatively_charged': 683, 'new_target_lines': 174, 'canonical_delta': 0}))
