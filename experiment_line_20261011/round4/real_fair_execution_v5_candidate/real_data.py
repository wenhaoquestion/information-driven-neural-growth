"""First-seed Landsat development entry; no import-time NumPy or data access.

This is prospective source, not a grant. A live real TrialCapability and exact
independent execution approval are required before either raw training bytes or
NumPy is loaded. The saved split and scaling are used without RNG regeneration.
"""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import io
import json
import os
import stat

BASE = Path(__file__).absolute().parent
PROJECT = BASE.parents[2]
ROUND = BASE.parent
TRAIN = ROUND / 'data_provenance/sat.trn'
SPLIT = ROUND / 'configs/satellite_split.json'
TRAIN_SHA = 'e896dc88a960fa2404160fc4c3cb3dc53fcf4afd80ba920bf2d261bd42d12613'
SPLIT_SHA = '181c14c40cb0da915fbc5328a9b8a7b080530261aeb943b77703e3a4de295160'
LABELS = [1, 2, 3, 4, 5, 7]
SIZES = (3102, 662, 671)
ARRAY_SHA = (
 'b14eb6c9e77b69c17c3321178bc7b0e0c2d3a9cb50cccaac1ed18b300bdc6ec7',
 '3c420918c59f8d75977c490e3e1722e36e952b88b3a9562b07097c1870825138',
 '27e14c165aa83f5a4e33a4987e2971f3af7940b8b91a38948c91f489c3745d8d',
 'd871782bf526c8a845e671b790cba37aeadc288f4c8e801e9f19a1736dd56532',
 '00dc58f73d8e493afedec0b634ad568d92029f2a0e2457f030e733de98c65cdc',
 'c1694d41c58cbebd0fdc6ab052dee5c458788d7e81a8c276237828fa7bc0c02e')
INDEX_SHA = (
 '323aafb2cedd980074bfa00fb7ed147cfc6b979b3794b25f53aa332f7c046fd0',
 'cb807b3395483eed13196624dc07d8ac74c067445ff85211bf9401a377eeaf4a',
 '7c95c6370236255de5c1eac268188a939b88672bdfaa3c4964db9a122a7a6963')
MEAN_SHA = 'edc16678e573752f33147c4d890417eb6c435a96c67bb8ec92a34b40b8007947'
STD_SHA = '1b4af68fce41008e4ba7462a164f8c431d684397e639f227f8d1036fe9644f3d'
_TOKEN = object()
_USED_PID = None


class RealDataRejected(RuntimeError):
    pass


def need(ok, reason):
    if not ok:
        raise RealDataRejected(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_exact(path, ceiling, expected=None):
    """Bounded regular single-link read with no symlink component or mutation."""
    path = Path(path).absolute()
    need(str(path) == str(path.resolve()), 'noncanonical/symlink input')
    for component in (path, *path.parents):
        need(not component.is_symlink(), 'symlink input ancestor')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= ceiling,
             'input file type/link/byte quota')
        raw = bytearray()
        while len(raw) <= ceiling:
            piece = os.read(fd, min(65536, ceiling + 1 - len(raw)))
            if not piece:
                break
            raw.extend(piece)
        after = os.fstat(fd)
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
             (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), 'input changed during read')
        need(len(raw) == before.st_size <= ceiling, 'input read quota/short read')
        raw = bytes(raw)
        need(expected is None or sha(raw) == expected, 'input digest mismatch')
        return raw
    finally:
        os.close(fd)


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    def constant(value):
        raise RealDataRejected('nonfinite JSON constant: ' + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def digest(arrays):
    result = hashlib.sha256()
    for array in arrays:
        result.update(str(array.shape).encode())
        result.update(str(array.dtype).encode())
        result.update(array.tobytes(order='C'))
    return result.hexdigest()


@dataclass(frozen=True)
class RealDevelopmentData:
    x: object
    y: object
    gate_x: object
    gate_y: object
    dev_x: object
    dev_y: object
    indices: tuple
    digest: str
    admission_sha256: str
    _token: object

    def arrays(self):
        return self.x, self.y, self.gate_x, self.gate_y, self.dev_x, self.dev_y

    def specification(self):
        return dict(provenance='existing_landsat_development', split_seed=20114001,
                    training_sha256=TRAIN_SHA, split_sha256=SPLIT_SHA,
                    d=36, c=6, n=3102, g=662, v=671, sha256=self.digest,
                    array_sha256=list(ARRAY_SHA), row_order_sha256=list(INDEX_SHA),
                    preprocessing='saved_fit_only_mean_and_population_std',
                    mean_sha256=MEAN_SHA, std_sha256=STD_SHA)

    def validate(self):
        need(self._token is _TOKEN, 'unowned real data')
        arrays = self.arrays()
        need(digest(arrays) == self.digest, 'real data changed after entry')
        for j, array in enumerate(arrays):
            need(array.flags.c_contiguous and not array.flags.writeable and
                 array.dtype.str == ('<f8' if j % 2 == 0 else '<i8') and
                 sha(array.tobytes(order='C')) == ARRAY_SHA[j], 'real array identity/dtype/readonly')
        for j, indices in enumerate(self.indices):
            need(indices.dtype.str == '<i8' and indices.shape == (SIZES[j],) and
                 not indices.flags.writeable and sha(indices.tobytes(order='C')) == INDEX_SHA[j],
                 'actual native row identity')
        return self


def require_real(data, model_seed):
    need(type(data) is RealDevelopmentData and type(model_seed) is int and model_seed == 20114300,
         'only the separately admitted first real seed is permitted')
    return data.validate()


def load_real(capability, *, arm, seed, approval_path, approval_sha256):
    """Exactly one raw load in each admitted fit process; failure never retries."""
    global _USED_PID
    need(_USED_PID is None, 'real entry already consumed in this process')
    from entry_gate import authorize_data_entry
    grant = authorize_data_entry(capability, arm=arm, seed=seed,
                                 approval_path=approval_path, approval_sha256=approval_sha256)
    _USED_PID = os.getpid()  # Consume before any numerical import/data load.
    grant.check()
    import numpy as np
    need(np.__version__ == '2.3.5', 'unreviewed NumPy version')
    train_bytes = read_exact(TRAIN, 2 * 1024**2, TRAIN_SHA)
    split_bytes = read_exact(SPLIT, 65536, SPLIT_SHA)
    info = parse(split_bytes)
    need(set(info) == {'source_sha256','seed','labels','parts','sizes','class_counts','mean','std'},
         'saved split schema differs')
    need(info['source_sha256'] == TRAIN_SHA and info['seed'] == 20114001 and
         info['labels'] == LABELS and info['sizes'] == list(SIZES), 'saved split identity')
    parts = info['parts']
    need(type(parts) is list and len(parts) == 3 and all(type(p) is list for p in parts), 'partition schema')
    need(all(len(p) == size and all(type(i) is int for i in p) and p == sorted(p)
             for p, size in zip(parts, SIZES)), 'partition sizes/order/types')
    need(sorted(sum(parts, [])) == list(range(4435)), 'partitions must be disjoint and exhaustive')
    indices = tuple(np.array(p, dtype=np.int64) for p in parts)
    for j, idx in enumerate(indices):
        need(sha(idx.tobytes()) == INDEX_SHA[j], 'historical row digest differs')
    raw = np.loadtxt(io.BytesIO(train_bytes), dtype=np.float64)
    need(raw.shape == (4435,37) and bool(np.isfinite(raw).all()) and
         np.array_equal(raw, np.floor(raw)), 'raw training geometry/finite integers')
    features = raw[:,:36]
    labels = raw[:,36].astype(np.int64)
    need(np.unique(labels).tolist() == LABELS and features.min() >= 0 and features.max() <= 255,
         'raw vocabulary/feature range')
    encoded = np.array([LABELS.index(int(label)) for label in labels], dtype=np.int64)
    counts = [[int(np.sum(labels[idx] == label)) for label in LABELS] for idx in indices]
    need(counts == info['class_counts'], 'saved class counts differ')
    mean = np.array(info['mean'], dtype=np.float64)
    std = np.array(info['std'], dtype=np.float64)
    need(mean.shape == std.shape == (36,) and bool(np.isfinite(mean).all()) and
         bool(np.isfinite(std).all()) and bool((std > 0).all()), 'saved scaling malformed')
    need(sha(mean.tobytes()) == MEAN_SHA and sha(std.tobytes()) == STD_SHA, 'scaling digest differs')
    # This independently verifies saved fit-only preprocessing. The saved arrays
    # below remain the actual transform; no regenerated split or fitted dev scale.
    fit_features = features[indices[0]]
    verified_mean = fit_features.mean(axis=0)
    verified_std = fit_features.std(axis=0, ddof=0)
    verified_std[verified_std == 0] = 1
    need(np.array_equal(mean, verified_mean) and np.array_equal(std, verified_std),
         'saved mean/std do not equal fit-only preprocessing')
    standardized = (features - mean) / std
    arrays = []
    for idx in indices:
        arrays.extend((np.ascontiguousarray(standardized[idx], dtype=np.float64),
                       np.ascontiguousarray(encoded[idx], dtype=np.int64)))
    for j, array in enumerate(arrays):
        need(bool(np.isfinite(array).all()) and sha(array.tobytes()) == ARRAY_SHA[j],
             'actual processed partition differs from historical audited bytes')
        array.flags.writeable = False
    for idx in indices:
        idx.flags.writeable = False
    grant.check()
    return RealDevelopmentData(*arrays, indices, digest(arrays), approval_sha256, _TOKEN).validate()
