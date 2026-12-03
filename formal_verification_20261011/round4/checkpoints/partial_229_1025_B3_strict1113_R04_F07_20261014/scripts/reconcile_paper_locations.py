"""Match complete statement tokens to unique manuscript locations, without proof credit."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re

B = Path(__file__).resolve().parents[1]
P = B.parent
paper = (B/'manuscript/unified_research_paper.tex').read_text()
queue = json.loads((B/'round4/paper_location_reconciliation_queue.json').read_text())['records']
prior_path = B/'paper_support/additional_locations.json'
if prior_path.exists():
    prior_ids = {x['source_claim_id'] for x in json.loads(prior_path.read_text())['items']}
    queued_ids = {x['id'] for x in queue}
    registry = json.loads((B/'audit/claim_registry.json').read_text())
    queue += [{'id': c['id'], 'title': c.get('title', c['id']), 'source': c['canonical_source']}
              for c in registry['claims'] if c['id'] in prior_ids-queued_ids]

def normalize(text):
    text = re.sub(r'\\label\{[^}]*\}', '', text)
    text = re.sub(r'\\(ref|eqref|autoref)\{(?:finite|curvature|quartet|lasttwo|smooth|information|splitting|evidence|retained|quadratic|memory|budget|recourse|adam)-', r'\\\1{', text)
    return re.sub(r'\s+', '', text)

sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
pattern = re.compile(r'\\begin\{(theorem|lemma|proposition|corollary|remark)\}(.*?)\\end\{\1\}', re.S)
blocks = [(m, normalize(m[0])) for m in pattern.finditer(paper)]
items = []
for record in queue:
    source = record['source']
    path = P/source['path']
    if path.suffix != '.tex':
        continue
    raw = path.read_text()
    passage = '\n'.join(raw.splitlines()[source['line_start']-1:source['line_end']])
    source_blocks = list(pattern.finditer(passage))
    if len(source_blocks) != 1:
        continue
    found = [m for m, n in blocks if n == normalize(source_blocks[0][0])]
    if len(found) != 1:
        continue
    match = found[0]
    anchors = list(re.finditer(r'\\label\{app:([^}]+)\}', paper[:match.start()]))
    if not anchors:
        continue
    appendix = anchors[-1][1]
    items.append({'source_claim_id': record['id'], 'paper_label': 'app:'+appendix,
        'appendix': appendix, 'paper_line_start': paper[:match.start()].count('\n')+1,
        'paper_line_end': paper[:match.end()].count('\n')+1, 'source_label': record['title'],
        'source_locations': [{'path': source['path'], 'line': source['line_start'], 'sha256': sha(raw)}],
        'relation': 'exact_statement_text_after_whitespace_and_label_namespace_normalization',
        'statement_sha256': sha(source_blocks[0][0]), 'paper_statement_sha256': sha(match[0]),
        'normalized_statement_sha256': sha(normalize(match[0])),
        'scope': 'Location reconciliation only, no new mathematical or proof-status credit.'})
result = {'created_utc': datetime.now(timezone.utc).isoformat(), 'paper_sha256': sha(paper),
    'status': 'unique_statement_matches_checked',
    'normalization': 'Remove label declarations, remove appendix prefixes from refs, remove whitespace; every other statement token must match exactly.',
    'items': items}
(B/'paper_support/additional_locations.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({'unique_exact_locations': len(items), 'paper_sha256': sha(paper)}))
