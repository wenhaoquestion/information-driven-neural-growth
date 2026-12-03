"""Verify completion-compatible telescoping before any switch-path outcomes arrive."""
import itertools
import json
import math
from pathlib import Path


def gains(before, after):
    return math.log1p(-after)-math.log1p(-before), math.log(after)-math.log(before)


def compare(path):
    contributions=[gains(a,b) for a,b in zip(path,path[1:])]
    joint=[math.fsum(values) for values in zip(*contributions)]
    direct=gains(path[0],path[-1])
    assert max(abs(x-y) for x,y in zip(joint,direct))<1e-12
    separate=[sum(min(v) for v in contributions),sum(max(v) for v in contributions)]
    sharp=[min(joint),max(joint)]
    assert separate[0]<=sharp[0]+1e-12 and sharp[1]<=separate[1]+1e-12
    return sharp,separate


if __name__=="__main__":
    n=strict=0
    for path in itertools.product((.125,.25,.5,.75,.875),repeat=5):
        sharp,loose=compare(path)
        strict += int(loose[1]-loose[0] > sharp[1]-sharp[0]+1e-12)
        n+=1
    sharp,loose=compare((.125,.875,.125))
    assert sharp==[0.,0.] and loose[0]<0<loose[1]
    result=dict(paths=n,strictly_wider_independent_bounds=strict,
                cancellation_example=dict(probabilities=[.125,.875,.125],sharp=sharp,independent=loose))
    Path(__file__).with_suffix(".json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
