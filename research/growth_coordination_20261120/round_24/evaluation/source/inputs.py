"""Strict reader for the original, label-free field panels. Feedback is a separate first-due tape."""
from pathlib import Path
import numpy as np

FIELDS=("start","timestamp","x","q","m","b","bank_joint")


def load_inputs(path):
    """Load one site-clock file into read-only C-order arrays; start[t]:start[t+1] is original issue t."""
    with np.load(Path(path),allow_pickle=False) as archive:
        if tuple(archive.files)!=FIELDS:raise ValueError("unexpected field archive arrays")
        data={k:archive[k] for k in FIELDS}
    n=35056
    dtypes=("i4","S25","i1","f8","f8","f8","f8")
    shapes=((49,),(n,),(n,26),(n,4),(n,),(n,),(n,4))
    for k,dt,shape in zip(FIELDS,dtypes,shapes,strict=True):
        a=data[k]
        if a.dtype!=np.dtype(dt) or a.shape!=shape or not a.flags.c_contiguous:raise ValueError(f"invalid archive array {k}")
        a.setflags(write=False)
    start=data["start"]
    if not (start[0]==0 and start[24]==17516 and start[-1]==n and np.all(np.diff(start)>0)):raise ValueError("invalid issue grid")
    return data
