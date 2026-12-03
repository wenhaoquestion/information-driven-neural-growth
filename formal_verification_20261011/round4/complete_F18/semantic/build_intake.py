"""F18 bounded static text intake. No scientific program imports or execution."""
from pathlib import Path
from collections import Counter
import hashlib
import json

ROOT = Path(__file__).resolve().parents[4]
ROUND = ROOT / 'formal_verification_20261011/round4'
OUT = Path(__file__).resolve().parent
CONTROL = ROOT / 'research/continuous_20261012'
TARGET = 'phase9/research_20261007/research/adversarial/coordinate_obstructions.tex'
PARENT = 'phase9/research_20261007/manuscript/coordinate_obstructions.tex'
TARGET_SHA = '2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e'
PARENT_SHA = '4c413c7b7ce150d61f7c949f4e05cbbf21c6c140fb2b002052db1642fad8ba36'
PREFIX = 'SRC-F09-F18-adversarial-'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def objsha(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())

def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

assert json.loads((CONTROL / 'CONTROL.json').read_text()).get('mode') == 'active'
assert not (CONTROL / 'STOP.json').exists(), 'STOP wins'
admission = json.loads((ROUND / 'complete_F18/ADMISSION.json').read_text())
assert admission['task_id'] == 'R04-F18-CU4-ENVELOPE01'
names = ['manual_semantic_reviews.json', 'source_semantic_inventory.json',
         'source_dependency_graph.json', 'corpus_coverage.json', 'audit_progress.json']
raw = {name: (ROUND / name).read_bytes() for name in names}
docs = {name: json.loads(data) for name, data in raw.items()}
manual, inv, graph, corpus, progress = [docs[name] for name in names]
assert len(manual['sources']) == len(inv['sources']) == 107
assert not manual.get('partial_sources') and not inv.get('partial_sources')
assert [progress[k] for k in ['frozen_groups_fully_read_in_round4',
        'frozen_path_copies_covered_in_round4', 'frozen_source_lines_read_in_round4']] == [107,153,24481]
assert progress['pending_frozen_exact_byte_groups'] == 33
assert progress['initial_text_files_outside_frozen_byte_groups'] == 809
assert inv['semantic_denominator_complete'] is False
assert sum(s['line_count'] for s in inv['sources']) == 24481
assert sum(len(s.get('exact_byte_copy_paths', s.get('exact_byte_paths', []))) for s in inv['sources']) == 153

# Full bytes are used only to bind the existing frozen object and total metadata.
# Only the first 40 source lines enter passages, snapshots, or semantic comparison.
data = (ROOT / TARGET).read_bytes()
assert sha(data) == TARGET_SHA and len(data.splitlines()) == 214
excerpt = b''.join(data.splitlines(keepends=True)[:40])
lines = excerpt.decode().splitlines(keepends=True)
assert len(lines) == 40
frozen_rel = 'formal_verification_20261011/audit/frozen_sources/' + TARGET
assert sha((ROOT / frozen_rel).read_bytes()) == TARGET_SHA
group = next(g for g in corpus['frozen_groups'] if g['sha256'] == TARGET_SHA)
assert group['status'] == 'pending_individual_pass' and group['reviewed_path'] is None
assert group['paths'] == [TARGET]
parent = next(s for s in inv['sources'] if s['path'] == PARENT)
assert parent['sha256'] == PARENT_SHA
parent_bytes = (ROOT / PARENT).read_bytes()
assert sha(parent_bytes) == PARENT_SHA
plines = parent_bytes.decode().splitlines(keepends=True)
parent_ids = ['SRC-F07-F06-P9-01-' + s for s in ['01','02','08','09','10']]
parents = [s for s in parent['segments'] if s['id'] in parent_ids]
assert len(parents) == 5
for s in parents:
    a,b = s['lines']
    assert s['original_passage'] == ''.join(plines[a-1:b])
    assert s['passage_sha256'] == sha(s['original_passage'].encode())

def make_segment(suffix, a, b, title, classification, deps, notes, claims=None):
    passage = ''.join(lines[a-1:b])
    return dict(id=PREFIX+suffix, lines=[a,b], title=title,
        classification=classification, dependencies=deps, parent_claim_ids=claims or [],
        original_passage=passage, passage_sha256=sha(passage.encode()),
        source=dict(path=TARGET, sha256=TARGET_SHA, frozen_path=frozen_rel,
                    line_start=a, line_end=b),
        scope_notes=notes, review_status='partial_source_passage_read_no_proof_credit',
        formal_status='not_reviewed_against_lean', full_source_read=False,
        standalone_registry_candidate=False, source_record_credit=0, proof_credit=0)

segments = [
    make_segment('scope',1,5,'Historical insert and explicit hierarchy nonimplication',
        'scope_and_nonimplication',[],
        'The source identifies curvature degree as r and explicitly disclaims a hierarchy lower bound. The self-contained-insert comment is source metadata, not a verified proof-completeness assessment.'),
    make_segment('oriented-model',6,13,'Generator, classical coordinate, and oriented endpoint integrals',
        'human_reviewed_exact_passage_duplicate',['SRC-F07-F06-P9-01-01','SRC-F07-F06-P9-01-08'],
        'Nonzero polynomial g>=0 on [0,1], phi second derivative g, h integral of sqrt(g). Preserve Bminus=Bphi(0,1)=integral t*g and Bplus=Bphi(1,0)=integral (1-t)*g. Exact local text equality to accepted manuscript lines106–113; no whole-file alias or global dedup.'),
    make_segment('envelopes',14,25,'Degree-at-most envelopes with a common generator inside each ratio',
        'human_reviewed_exact_passage_duplicate',['SRC-F07-F06-P9-01-08'],
        'L_r and U_r independently take the supremum over nonzero nonnegative polynomial curvatures of degree<=r and distinct u,v in [0,1]. h and phi in a ratio must belong to the same g. This is not a fixed-generator, fixed-source, or hierarchy-price statement. Exact local text equality to accepted manuscript lines114–125.'),
    make_segment('inverse-statement',26,36,'Inverse logarithmic obstruction statement with a separate upper-bound dependency',
        'human_reviewed_semantic_passage_duplicate',['SRC-F07-F06-P9-01-09','SRC-F07-F06-P9-01-02'],
        'For each integer m>=2 the statement asserts strictly positive curvature of exact degree2m-2 and A²/Bminus=Hm²/(2Hm-H2m)~log(m). The Theta(log(r+2)) conclusion explicitly combines this witness lower behavior with the Phase8 uniform upper estimate. The source proof is not closed within the admitted40lines. Local statement comparison matches the accepted parent with changed upper-bound citation wording and line wrapping; it grants no new record or proof credit.',
        ['F07-coordinate-obstructions-the-inverse-logarithm-cannot-be-removed','F07-all-capacity-bound-lem-poly-h-new']),
    make_segment('open-proof-prefix',37,40,'Unclosed proof prefix defining a geometric sum',
        'incomplete_source_proof_fragment',['SRC-F07-F06-P9-01-10'],
        'Only begin-proof, Set, display opener, and q_m(t)=sum(j=0..m-1)(1-t)^j are inspected. The expression continues beyond line40. No target-source curvature construction, continuation, exact integral calculation, asymptotic proof, or proof closure after line40 is credited. The accepted parent has a longer analogous proof, which cannot replace inspection of target41–214.')
]
assert [(s['lines'][0],s['lines'][1]) for s in segments] == [(1,5),(6,13),(14,25),(26,36),(37,40)]
assert ''.join(s['original_passage'] for s in segments).encode() == excerpt
assert ''.join(lines[5:13]) == ''.join(plines[105:113])
assert ''.join(lines[13:25]) == ''.join(plines[113:125])
assert ''.join(lines[25:32]) == ''.join(plines[125:132])
assert ''.join(lines[36:40]) == ''.join(plines[135:139])

edges = [dict(dependent=s['id'], prerequisite=p, relation='partial_source_local_comparison_or_parent_context',
              source=s['source'], proof_transfer=False)
         for s in segments for p in s['dependencies']]
next_boundary = dict(path=TARGET, sha256=TARGET_SHA, line_start=41, line_end=80,
    total_file_lines=214, status='pending_unread_partial_continuation', read_in_this_tranche=False,
    unread_intervals=[[41,214]], reason='Resume the open proof at line41. Lines41–80 are a proposed next window only; no content beyond40 was semantically inspected in F18.')
partial = dict(path=TARGET, sha256=TARGET_SHA, line_count=214,
    read_scope='Only lines1–40 read and inventoried; source bytes and214-line count are metadata. Lines41–214 remain unread.',
    reviewed_intervals=[[1,40]], unread_intervals=[[41,214]], reviewed_line_count=40,
    full_file_semantic_inventory_pass=False, mathematical_correctness_certified=False,
    frozen_path=frozen_rel, exact_byte_copy_paths=[TARGET],
    excerpt_snapshot='excerpts/coordinate_obstructions.L1-L40.tex', excerpt_sha256=sha(excerpt),
    segments=segments, source_record_credit=0, proof_credit=0,
    next_unprocessed_segment=next_boundary)
candidates = inv['F14_semantic_tranche']['candidate_obligations_pending_global_dedup']
orientation = inv['pending_orientation_intake']
preserved = dict(manual_sources_object_sha256=objsha(manual['sources']),
    inventory_sources_object_sha256=objsha(inv['sources']),
    staged_obligations_object_sha256=objsha(inv['staged_obligations']),
    staged_counts_object_sha256=objsha(inv['staged_counts']),
    dependency_edges_object_sha256=objsha(graph['edges']),
    candidate_obligations_object_sha256=objsha(candidates), candidate_count=len(candidates),
    pending_orientation_intake_object_sha256=objsha(orientation),
    requirement='Preserve all old objects exactly. Copy their existing values; do not replace with these hashes. No OP1–OP4, candidate disposition, global dedup, or full-source classification changes.')
stage = dict(schema_version=2, proposal_only=True, partial_schema='separate_partial_sources_v1',
    sources=[], partial_sources=[partial], partial_staged_obligations=segments,
    partial_staged_counts=dict(Counter(s['classification'] for s in segments)), dependency_edges=edges,
    external_dependency_nodes=[], standalone_candidate_obligations=[], new_claim_candidates=[],
    historical_baseline=dict(full_source_groups=107,full_path_copies=153,full_source_lines=24481,
                            partial_source_entries=0,partial_reviewed_lines=0),
    proposed_added_full_reads=dict(groups=0,path_copies=0,source_lines=0),
    proposed_totals_after_intake=dict(full_source_groups=107,full_path_copies=153,full_source_lines=24481),
    partial_inventory_delta=dict(source_entries=1,path_entries=1,reviewed_unique_lines=40,segments=5),
    partial_inventory_after_intake=dict(source_entries=1,path_entries=1,reviewed_unique_lines=40,segments=5),
    preserve_existing=preserved, next_unprocessed_segment=next_boundary,
    remaining_frozen_pending_groups_after_proposed_intake=33,
    unfrozen_initial_text_files_still_unresolved=809, source_record_credit_applied=0,
    proof_credit_applied=0, recommended_immediate_new_canonical_records=[], canonical_mutations=False,
    semantic_denominator_complete=False,
    integration_policy='Append partial_sources and partial_staged_obligations separately. Do not append to full sources or full staged_obligations/counts. Corpus target remains pending_individual_pass; annotate reviewed intervals only. No full-group/path/line increment.')
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'excerpts').mkdir(exist_ok=True)
(OUT/partial['excerpt_snapshot']).write_bytes(excerpt)
write('STAGED_MANUAL_SOURCES.json',stage)
write('DEPENDENCY_EDGES.json',edges)
write('ACCEPTED_PARENT_CONTEXT.json',dict(path=PARENT,sha256=PARENT_SHA,
    status='previously_accepted_passages_reused_no_new_full_source_or_line_credit',
    segments=[{k:s[k] for k in ['id','lines','original_passage','passage_sha256','classification','hypotheses','scope_notes']} for s in parents]))
write('BASELINE_BINDINGS.json',dict(canonical_files=[dict(path=str((ROUND/n).relative_to(ROOT)),
    sha256=sha(raw[n]),bytes=len(raw[n])) for n in names],preserve_existing=preserved,
    corpus_target_object=group,source_frozen_sha256=TARGET_SHA,
    no_existing_partial_entries_verified=True))
write('LINE_ACCOUNTING.json',dict(new_scientific_source_read_union=[dict(path=TARGET,sha256=TARGET_SHA,
    ranges=[[1,40]],unique_lines=40,prior_accepted_semantic_overlap=0,full_source_read=False)],
    accepted_context_reused=[dict(path=PARENT,sha256=PARENT_SHA,ranges=[[1,22],[104,154]],
    unique_lines=73,new_line_credit=0,ledger_overlap='Accepted full313line source and its F06 normalized inventory; exact passage/source checks retained.'),
    dict(path=PARENT,sha256=PARENT_SHA,ranges=[[93,103]],unique_lines=11,new_line_credit=0,
    purpose='Incidental prior-package schema sample displayed accepted partition context.'),
    dict(path='phase9/research_20261007/manuscript/coordinate_experiment.tex',
    sha256='94821466f241bffd24f548061284e64bd362449d5819055c5a992c4c79557f49',
    ranges=[[1,16]],unique_lines=16,new_line_credit=0,purpose='Accepted F17 segment used as record-schema sample.')],
    accepted_context_unique_lines_displayed=100,new_unique_scientific_lines=40,
    conservative_scientific_lines_including_accepted_context=140,semantic_cap=600,
    source_fullread_line_delta=0,source_partial_line_delta=40,
    root_union_note='Root reported115new context lines separately; target overlap must be unioned by path/range, never double counted.40+115=155 is a conservative disjoint subtotal, not a final root ledger.',
    metadata_only=['Complete target/frozen/parent byte hashes and line counts; no semantic credit for unread target41–214.',
    'Canonical JSON and old package schema/opaque preservation fields; not new scientific source coverage.'],
    uninspected_target_ranges=[[41,214]],next_boundary=next_boundary))
write('INTAKE_VALIDATION.json',dict(status='PASS',validation_kind='static_source_and_schema_validation_only',
    checks=['Live CONTROL active; STOP absent before assembly.',
    'Admission task F18; independent50second allocation.',
    'Both full-source arrays contain107objects; inventory source sum24481; exact path copies153.',
    'No existing partial_sources in either canonical array.',
    'Frozen target group pending; one path; full target and freeze SHA match;214line metadata verified.',
    'Only1–40 forms snapshot and semantic passages; five segments exactly partition all40lines.',
    'Each new segment passage hash matches exact bounded bytes.',
    'Five accepted parent segments match original current source bytes/hash;73context lines reused.',
    'Target6–13 equals parent106–113; target14–25 equals parent114–125.',
    'Target26–32 equals parent126–132; remaining statement compared with citation/line-wrap change.',
    'Target37–40 equals parent136–139 only; proof is explicitly open.',
    'Full source delta0/0/0; partial inventory1entry40lines5segments.',
    'All old source objects, candidates, orientation, obligations/counts and edges bound for exact preservation.',
    'No scientific code import/run, proof execution, raw array inspection, numeric certificate or global dedup.'],
    old_canonical_files_unchanged=all((ROUND/n).read_bytes()==raw[n] for n in names),
    formal_credit=0,source_record_credit=0,semantic_denominator_complete=False,
    remaining_boundaries=['Target41–214 unread; next41–80 only proposed.',
    'Original target proof closure, harmonic calculation, interpolation and subsequent claims not inspected.',
    'Existing candidate and OP1–OP4 review/global dedup pending.',
    'Raw arrays, historical scientific execution, precision certification and prior computational limitations remain deferred.']))
print(json.dumps(dict(status='PASS',full_totals=[107,153,24481],partial=[1,40,5],
    new_scientific_lines=40,accepted_context_lines=100,edges=len(edges),canonical_unchanged=True)))
