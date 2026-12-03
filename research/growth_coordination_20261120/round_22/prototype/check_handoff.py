"""Compare public evaluation pins to the frozen numerical module and portable release."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    public=HERE.parent/'evaluation/implementation_lock.json'
    record=json.loads(public.read_text())
    paths=[HERE/'gate_head.py',HERE.parents[1]/'round_21/prototype/a_head.py',HERE/'model_lock.json',HERE/'shared_model.zip',
           HERE.parents[1]/'round_19/prototype/tree_head.py']
    pins={path.relative_to(ROOT).as_posix():digest(path) for path in paths}
    for name,h in pins.items():assert record['sha256'][name]==h
    (HERE/'evaluator_handoff.json').write_text(json.dumps(dict(status='PASS',public_implementation_lock_sha256=digest(public),
            duplicate_execution=False,model_files=pins),indent=2)+'\n')


if __name__=='__main__':main()
