"""Generated, tiny fixtures only. No filesystem data or real rollout API."""
from dataclasses import dataclass
import hashlib
import numpy as np

_TOKEN = object()
RESERVED_DEVELOPMENT_SEEDS = frozenset(range(20114300, 20114304))


class RolloutNotAuthorized(RuntimeError):
    pass


@dataclass(frozen=True)
class SyntheticData:
    seed: int
    x: np.ndarray
    y: np.ndarray
    gate_x: np.ndarray
    gate_y: np.ndarray
    dev_x: np.ndarray
    dev_y: np.ndarray
    _token: object
    digest: str

    def specification(self):
        return dict(provenance='generated_synthetic_only', generator_seed=self.seed,
                    d=self.x.shape[1], c=6, n=len(self.y), g=len(self.gate_y),
                    v=len(self.dev_y), sha256=self.digest)

    def validate(self):
        if self._token is not _TOKEN or self.seed in RESERVED_DEVELOPMENT_SEEDS:
            raise RolloutNotAuthorized('Only task-created synthetic fixtures are authorized')
        arrays = (self.x, self.y, self.gate_x, self.gate_y, self.dev_x, self.dev_y)
        if _digest(arrays) != self.digest:
            raise RolloutNotAuthorized('Synthetic fixture changed after generation')
        return self


def _digest(arrays):
    h = hashlib.sha256()
    for a in arrays:
        h.update(str(a.shape).encode()); h.update(str(a.dtype).encode())
        h.update(a.tobytes(order='C'))
    return h.hexdigest()


def make_synthetic(seed=91, n=8, g=4, v=4, d=6):
    if seed in RESERVED_DEVELOPMENT_SEEDS or not (2 <= n <= 16 and 2 <= g <= 8 and 2 <= v <= 8 and 5 <= d <= 8):
        raise RolloutNotAuthorized('Synthetic fixture shape/seed boundary exceeded')
    rng = np.random.default_rng(np.random.SeedSequence([int(seed), 9903]))
    arrays = []
    for count in (n, g, v):
        arrays.extend((rng.normal(size=(count, d)).astype(np.float64),
                       rng.integers(0, 6, size=count, dtype=np.int64)))
    for a in arrays:
        a.flags.writeable = False
    return SyntheticData(int(seed), *arrays, _TOKEN, _digest(arrays))


def require_synthetic(data, model_seed):
    if not isinstance(data, SyntheticData) or model_seed in RESERVED_DEVELOPMENT_SEEDS:
        raise RolloutNotAuthorized('Separate, unfurnished rollout clearance is required')
    return data.validate()


def run_real_data(*args, **kwargs):
    raise RolloutNotAuthorized('R04-E03 does not furnish real-data rollout clearance or a data loader')
