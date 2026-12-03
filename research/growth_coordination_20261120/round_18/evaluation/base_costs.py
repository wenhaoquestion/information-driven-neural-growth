"""Invoke the pinned directional calendar benchmark using this round's original issued panels."""
import hashlib
from pathlib import Path
import runpy
import sys

PREVIOUS=Path(__file__).resolve().parents[2]/"round_17"/"evaluation"/"base_costs.py"
EXPECTED="24889ecc1bffb2a084d4461352b0a41e0289eab018364de2fe9524b104611620"

if __name__=="__main__":
    if hashlib.sha256(PREVIOUS.read_bytes()).hexdigest()!=EXPECTED:
        raise ValueError("Round 17 standalone base benchmark changed")
    if len(sys.argv)==1:
        sys.argv.extend(["--directory",str(Path(__file__).resolve().parent)])
    runpy.run_path(str(PREVIOUS),run_name="__main__")
