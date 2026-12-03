"""Deterministic public issue files, hashes and boolean-grid serialization."""
from contextlib import contextmanager
import gzip
import hashlib
import io
import json
from pathlib import Path
import numpy as np


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def scalar(value):
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,np.ndarray):return value.tolist()
    raise TypeError(type(value).__name__)


def packed(value):
    return json.dumps(value,default=scalar,sort_keys=True,separators=(',',':'),allow_nan=False)


def write(path,value):
    with path.open('x') as f:
        json.dump(value,f,default=scalar,indent=2,allow_nan=False);f.write('\n')


@contextmanager
def compressed(path):
    with path.open('xb') as f, gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=5,mtime=0) as z, io.TextIOWrapper(z,encoding='utf-8',newline='') as text:
        yield text


def sig(joint,marginal):
    h=hashlib.sha256()
    for a in (joint,marginal):h.update(np.ascontiguousarray(a,dtype='>f8').tobytes())
    return h.hexdigest()
