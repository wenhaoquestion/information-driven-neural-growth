"""Reconstruct the Jersey City predictors from settled hours and issue fixed-state forecasts."""

import copy
from datetime import datetime
import hashlib
from numbers import Integral
from pathlib import Path
import sys
from threading import Lock

import numpy as np

from market_hours import NEW_YORK, eligible_hours, next_eligible, normalize_hour

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
PROJECT = COORD.parents[1]
APP = COORD.parent / "continuation_20261120/application"
sys.path[:0] = [str(COORD / "round_04/prototype"), str(APP)]
from benchmark import OnlineLogistic, location_tags
from features import FEATURE_NAMES, feature_bits
from bank_growth import BankGrowth, CalibratedGrowth


ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")
START = datetime(2024, 11, 1, tzinfo=NEW_YORK)
WARM_END = datetime(2025, 10, 31, 23, tzinfo=NEW_YORK)
TARGET = 40
_STATE_LOCK = Lock()  # Protect publication of references, never the training/forecast loops.


def code_hashes():
    """Project-relative hashes of the concrete implementation used for reconstruction."""
    paths = [
        Path(__file__).resolve(), HERE / "market_hours.py",
        APP / "features.py", APP / "benchmark.py", APP / "model.py", APP / "shared_offset/branch.py",
        COORD / "reversible/reversible.py", COORD / "round_03/checks/fixed_bank.py",
        COORD / "round_04/prototype/bank_growth.py",
    ]
    return {p.relative_to(PROJECT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def _features(stamp):
    weekday = stamp.weekday() < 5
    return location_tags(stamp, weekday, None), feature_bits(stamp, weekday, None)


class PublicDemandModel:
    """One chronological training writer. All predictions leave training state unchanged."""

    def __init__(self):
        self.base = OnlineLogistic()
        self.warm_tree = CalibratedGrowth(len(FEATURE_NAMES), cap=32, alpha=.05)
        self.frozen = self.growth = None
        self._warm_hours = self._n_hours = 0
        self._last = None
        self._history = hashlib.sha256()

    def _deployed_forecast(self, base, bits):
        single, leaf = self.frozen.forecast(base, bits)
        local, visit = self.growth.forecast(base, bits)
        values = (base, single, visit.fixed_probability, visit.hard_probability, visit.global_probability, local)
        return dict(zip(ARMS, values)), leaf, visit

    def _learn(self, stamp, count):
        tags, bits = _features(stamp)
        base = self.base.forecast(tags)
        y = int(count >= TARGET)
        if self.warm_tree is not None:
            _, leaf = self.warm_tree.forecast(base, bits)
            self.warm_tree.update(base, bits, y, leaf)
            self._warm_hours += 1
            if stamp == WARM_END:
                # Clone the lifetime detector before closing the warm tree's
                # search. The frozen copy still updates its served calibrations.
                self.growth = BankGrowth(self.warm_tree)
                self.frozen = self.warm_tree
                self.frozen.cap = 1 + len(self.frozen.events)
                self.warm_tree = None
        else:
            _, leaf, visit = self._deployed_forecast(base, bits)
            self.growth.update(base, bits, y, visit)
            self.frozen.update(base, bits, y, leaf)
        self.base.update(tags, base, y)
        self._n_hours += 1
        self._last = stamp

    def _snapshot(self):
        # Receipt updates are copy-on-write. A shallow snapshot pins every
        # learner and all metadata for an entire panel while it is being read.
        with _STATE_LOCK:
            return copy.copy(self)

    def update_settled(self, rows):
        """Atomically append a contiguous batch of already validated archive labels."""
        staged = self._snapshot()
        prior_history = staged._history
        expected = START if staged._last is None else next_eligible(staged._last)
        digest = prior_history.copy()
        batch = []
        for record in rows:
            try:
                timestamp, count = record
                stamp = normalize_hour(timestamp)
            except (TypeError, ValueError) as exc:
                raise ValueError("expected an eligible hour and its integer count") from exc
            if not isinstance(count, Integral) or isinstance(count, (bool, np.bool_)) or count < 0:
                raise ValueError("count must be a nonnegative integer")
            if stamp != expected:
                raise ValueError(f"expected the next settled hour {expected.isoformat()}, got {stamp.isoformat()}")
            count = int(count)
            batch.append((stamp, count))
            digest.update(f"{stamp.isoformat()},{count}\n".encode("ascii"))
            expected = next_eligible(stamp)
        if not batch:
            return
        # Work on a private copy so a failed receipt cannot leave a partially
        # advanced model, digest, or FTRL update. The retained hash supports
        # streaming reconstruction without storing historical counts here.
        staged.base, staged.warm_tree, staged.frozen, staged.growth = copy.deepcopy(
            (staged.base, staged.warm_tree, staged.frozen, staged.growth))
        staged._history = digest
        for stamp, count in batch:
            staged._learn(stamp, count)
        with _STATE_LOCK:
            if self._history is not prior_history:
                raise ValueError("another settled batch advanced the model; check the new cutoff before appending")
            self.__dict__.update(vars(staged))

    def predict(self, timestamp):
        """Return the six probabilities for a future eligible hour, without updating."""
        return self._snapshot()._predict_hour(normalize_hour(timestamp))

    def _predict_hour(self, stamp):
        if self.growth is None:
            raise ValueError("complete the November 2024–October 2025 warm-up before forecasting")
        if stamp <= self._last:
            raise ValueError("prediction hour must follow all settled training labels")
        tags, bits = _features(stamp)
        values, _, _ = self._deployed_forecast(self.base.forecast(tags), bits)
        return values

    def forecast_month(self, year, month):
        """Forecast all eligible target hours from one unchanged allowable month-end state."""
        state = self._snapshot()
        hours = eligible_hours(year, month)
        if state.growth is None or next_eligible(state._last).month == state._last.month:
            raise ValueError("monthly issuance needs a commissioned, complete month-end training state")
        if (year - state._last.year) * 12 + month - state._last.month < 2:
            raise ValueError("latest training month exceeds target month minus two")
        return [{"timestamp": stamp.isoformat(), **state._predict_hour(stamp)} for stamp in hours]

    def training_info(self):
        state = self._snapshot()
        tree = state.growth.tree if state.growth is not None else state.warm_tree
        return {
            "history_sha256": state._history.hexdigest(), "n_hours": state._n_hours,
            "warm_hours": state._warm_hours, "deployed_hours": state._n_hours - state._warm_hours,
            "last_timestamp": state._last.isoformat() if state._last is not None else None,
            "commissioned": state.growth is not None,
            "warm_width": state.frozen.cap if state.frozen is not None else None,
            "current_width": 1 + len(tree.events), "target_starts": TARGET,
            "warm_start": START.isoformat(), "warm_end": WARM_END.isoformat(),
            "previous_count_always_missing": True, "features": len(FEATURE_NAMES),
            "cap": tree.cap, "alpha": tree.alpha,
        }


def fit_history(rows):
    """Deterministic restart from scratch, using the same ordered archive versions."""
    model = PublicDemandModel()
    model.update_settled(rows)
    return model
