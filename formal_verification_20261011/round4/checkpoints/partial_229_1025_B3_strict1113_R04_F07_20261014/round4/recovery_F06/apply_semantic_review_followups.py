"""Apply two non-proof metadata follow-ups from independent semantic review."""
import json, hashlib
from pathlib import Path
from datetime import datetime, timezone
B=Path(__file__).resolve().parents[2]
O=Path(__file__).resolve().parent/'semantic_followups';O.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=B/'round4/manual_semantic_reviews.json'
assert sha(p)=='677fc86e4a569466e02e6c367dbb3a4160ad3a3f89656d1264326f6d4b8e443f'
assert not (O/'RECEIPT.json').exists()
(O/'before_manual_semantic_reviews.json').write_bytes(p.read_bytes())
d=json.loads(p.read_text())
node='EXT-iid-log-strong-law-crossing'
assert node not in d['external_dependency_nodes']
d['external_dependency_nodes'][node]='For an infinite iid stream with integrable log factors and strictly positive expected log factor, the strong law implies divergent log partial sums and almost-sure crossing of every finite positive product threshold; the stopping time and subsequent bounded-below factor must be modeled explicitly. Pending external proof obligation, not evidence of completed validity.'
matches=[s for source in d['sources'] for s in source['segments'] if s.get('id')=='SRC-F04-F06-retained-main-stale-betting']
assert len(matches)==1 and matches[0]['dependencies']==['F03-betting-theory-prop-betting-gate']
matches[0]['dependencies'].append(node)
d['next_task']='Continue the three named source files. Resolve global dedup and complete domains for the three derived Phase3 routes, the registered ridge assertion, two unsigned context variants, and the stale-betting stochastic counterexample. Their local adjudications are recorded; no proof completion or complete semantic denominator follows.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
receipt={'created_utc':datetime.now(timezone.utc).isoformat(),'independent_review_manifest':'round4/recovery_F06/b2/semantic_checkpoint_review/MANIFEST.json','independent_review_manifest_sha256':'201289fca2464c3f6fbc17c4e035ab34c44ea74d0d1529ca833aa0b64a3bf362','before_sha256':sha(O/'before_manual_semantic_reviews.json'),'after_sha256':sha(p),'changes':['Add explicit pending strong-law/positive-drift crossing dependency to stale-betting source node','Refresh next_task to reflect completed local Phase3 dispositions and remaining global dedup/domain work'],'canonical_source_assertions_changed':0,'proof_credit':0,'semantic_denominator_complete':False}
(O/'RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(receipt))
