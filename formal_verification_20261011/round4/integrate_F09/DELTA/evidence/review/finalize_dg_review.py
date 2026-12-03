#!/usr/bin/env python3
"""Metadata and text-integrity receipt only; no research-code execution."""
import time
START = time.monotonic()
import datetime, hashlib, json, re
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
LEDGER = OUT / 'DG_COMMAND_LEDGER.jsonl'
prior = [json.loads(line) for line in LEDGER.read_text().splitlines()]
previous = sum(row['elapsed_monotonic_seconds'] for row in prior)
assert previous < 15
control_dir = ROOT / 'research/continuous_20261012'
control = json.loads((control_dir / 'CONTROL.json').read_text())
assert control['mode'] == 'active'
assert not any((control_dir / name).exists() for name in ('STOP', 'STOP.json'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

paper = OUT / 'dg_paper.tex'
text = paper.read_text()
blocks = {}
for name in ('MAIN', 'APPENDIX', 'BIB'):
    begin, end = '% DG_' + name + '_BEGIN', '% DG_' + name + '_END'
    assert text.count(begin) == text.count(end) == 1
    content = text.split(begin)[1].split(end)[0]
    blocks[name.lower()] = {
        'begin_marker': begin, 'end_marker': end,
        'lines': len(content.strip().splitlines()),
        'characters': len(content),
    }
labels = re.findall(r'\\label\{([^}]+)\}', text)
assert len(labels) == len(set(labels))
refs = re.findall(r'\\(?:eqref|ref)\{([^}]+)\}', text)
assert set(refs) <= set(labels) | {'app:contracts'}
bib = re.findall(r'\\bibitem\{([^}]+)\}', text)
assert len(bib) == len(set(bib))
cites = [key.strip() for group in re.findall(r'\\cite\{([^}]+)\}', text) for key in group.split(',')]
assert set(cites) <= set(bib) | {'core-adam'}
assert not re.search(r'\b(?:Lean|checker|coverage|task|recovery.environment)\b', text, re.I)

sources = [
    'theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md',
    'theory_line_20261011/round4/deletion_gauge/SOURCE_INTERFACE.md',
    'theory_line_20261011/round4/deletion_gauge/source/numerics.py',
    'theory_line_20261011/round4/deletion_gauge/source/engine.py',
    'research/continuous_20261012/reviews/DELETE_GAUGE_COORDINATOR_DECISION_ZH.md',
    'research/continuous_20261012/reviews/DELETE_GAUGE_INDEPENDENT_INTAKE.md',
    'research/continuous_20261012/reviews/DELETE_GAUGE_PRIMARY_LITERATURE.md',
    'research/continuous_20261012/messages/coordinator/R04-F09-INTEGRATE-B3-DG01.sent_prompt.txt',
]
report = {
    'schema': 'DG_PAPER_SOURCE_REVIEW_V1',
    'recommendation': 'PASS_FOR_CONVENTIONAL_PAPER_INCLUSION_WITH_RETAINED_SCOPE',
    'mathematical_blockers': [],
    'draft': str(paper.relative_to(ROOT)),
    'draft_sha256': sha(paper),
    'draft_bytes': paper.stat().st_size,
    'blocks': blocks,
    'labels': labels,
    'citation_keys': sorted(set(cites)),
    'new_bibliography_keys': bib,
    'source_hashes': {source: sha(ROOT / source) for source in sources},
    'inspected_manuscript_base_sha256': '5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4',
    'canonical_mutations_by_reviewer': False,
    'compiler_checker_build_training_experiment_commands': 0,
    'local_compute_threads': 1,
    'local_command_budget_seconds': 15,
    'command_ledger': 'DG_COMMAND_LEDGER.jsonl',
    'control_mode': control['mode'],
    'control_updated_at_utc': control['updated_at_utc'],
    'live_stop_absent': True,
    'machine_checked_proof_credit_granted': False,
    'review_notes': 'DG_REVIEW_NOTES.md',
    'text_integrity_only': {
        'three_marker_pairs': True,
        'unique_local_labels': True,
        'references_resolved_against_inspected_base': True,
        'citation_keys_resolved_against_inspected_base': True,
        'excluded_administrative_terms_absent': True,
        'latex_compiled': False,
    },
}
(OUT / 'DG_REVIEW.json').write_text(json.dumps(report, indent=2) + '\n')
elapsed = time.monotonic() - START
row = {
    'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'command': ['python3', str(Path(__file__).resolve())],
    'elapsed_monotonic_seconds': elapsed,
    'cumulative_monotonic_seconds': previous + elapsed,
    'result': 'passed_metadata_and_text_integrity_only',
    'compiler_checker_build_experiment_commands': 0,
    'local_compute_threads': 1,
}
assert previous + elapsed < 15
with LEDGER.open('a') as stream:
    stream.write(json.dumps(row) + '\n')
manifest = {
    'files': {path.name: {'sha256': sha(path), 'bytes': path.stat().st_size}
              for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'DG_MANIFEST.json'},
    'local_command_monotonic_seconds': previous + elapsed,
    'budget_seconds': 15,
    'no_compilation_or_experiments': True,
}
(OUT / 'DG_MANIFEST.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'draft_sha256': report['draft_sha256'], 'draft_bytes': report['draft_bytes'],
                  'blocks': blocks, 'local_command_monotonic_seconds': previous + elapsed,
                  'manifest_sha256': sha(OUT / 'DG_MANIFEST.json')}, indent=2))
