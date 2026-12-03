"""Confirm that the field replay uses the sealed intervention and predecessor heads."""
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    public=HERE.parent/'evaluation/switch_lock.json'
    refs=json.loads(public.read_text())['sha256']
    locked=json.loads((HERE/'model_lock.json').read_text())['sha256']
    sources=[HERE/n for n in ('switch_head.py','API.md','model_lock.json','shared_model.zip','switch_fixture.json')]
    sources.extend(HERE.parents[1]/old for old in ('round_22/prototype/gate_head.py','round_21/prototype/a_head.py','round_19/prototype/tree_head.py'))
    pins={}
    for path in sources:
        k=path.relative_to(ROOT).as_posix()
        assert sha(path)==refs[k],k
        if k in locked:assert locked[k]==refs[k]
        pins[k]=refs[k]
    result=dict(status='PASS',public_switch_lock_sha256=sha(public),source_sha256=pins)
    (HERE/'evaluator_handoff.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
