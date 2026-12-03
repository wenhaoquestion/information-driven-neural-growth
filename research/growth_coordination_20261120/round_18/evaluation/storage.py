"""Deterministic serialization for the public issuance ledger."""
import gzip
import hashlib
import io
import json
from contextlib import contextmanager


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")


def compact(data):
    return json.dumps(data, separators=(",", ":"), sort_keys=True, allow_nan=False)


@contextmanager
def compressed(path):
    with path.open("wb") as binary:
        with gzip.GzipFile(fileobj=binary, filename="", mode="wb", compresslevel=6, mtime=0) as stream:
            with io.TextIOWrapper(stream, encoding="utf-8", newline="") as text:
                yield text


