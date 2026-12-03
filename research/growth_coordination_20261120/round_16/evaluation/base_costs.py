"""Invoke the pinned directional calendar benchmark using this round's original issued panels."""
import hashlib
from pathlib import Path
import runpy
import sys

PREVIOUS=Path(__file__).resolve().parents[2]/"round_15"/"evaluation"/"base_costs.py"
EXPECTED="5a863a9dd1b2840a8edb1f43ff6ecf12950ef3d83e60a4a3a202555a5c9afc7a"

if __name__=="__main__":
    if hashlib.sha256(PREVIOUS.read_bytes()).hexdigest()!=EXPECTED:
        raise ValueError("Round 15 standalone base benchmark changed")
    if len(sys.argv)==1:
        sys.argv.extend(["--directory",str(Path(__file__).resolve().parent)])
    runpy.run_path(str(PREVIOUS),run_name="__main__")
