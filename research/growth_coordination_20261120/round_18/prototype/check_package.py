"""Extract the shared release, check all pins and reproduce both fixture receipts in isolation."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(p):
    with p.open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()


def main():
    frozen=HERE/'shared_model.zip';lock=HERE/'model_lock.json'
    pins=json.loads(lock.read_text())['sha256']
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp);rel=HERE.relative_to(ROOT)
        with zipfile.ZipFile(frozen) as pack:
            assert set(pack.namelist())==set(pins)|{(rel/'model_lock.json').as_posix()}
            pack.extractall(base)
        for p,h in pins.items():assert sha(base/p)==sha(ROOT/p)==h
        staged=base/rel
        assert sha(staged/'model_lock.json')==sha(lock)
        for test,receipt in [('test_protection_native.py','native_verification.json'),('test_budget_head.py','verification.json')]:
            subprocess.run([sys.executable,'-B',str(staged/test)],check=True,cwd=staged)
            assert sha(staged/receipt)==sha(HERE/receipt)
    out=dict(status='PASS',model_lock_sha256=sha(lock),package_sha256=sha(frozen),verified_files=len(pins),
             suites=['test_protection_native.py','test_budget_head.py'],both_regenerated_receipts_byte_identical=True)
    (HERE/'package_verification.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
