"""Direct north calendar and auxiliary south-given-north probabilities, updated at first release."""
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[2] / "round_19/evaluation"))
from joint_calendar import Calendar as JointCalendar, PREDICATES, STATES, month_index, panel

CALENDARS = ("base", "pooled", "month", "rolling")


@dataclass(frozen=True)
class Issued:
    auxiliary: np.ndarray
    marginal: np.ndarray
    probabilities: np.ndarray


class Calendar:
    def __init__(self, mode):
        if mode not in CALENDARS:
            raise ValueError("unknown north calendar")
        self.mode = mode
        self.aux = JointCalendar("base")
        self.pooled = np.zeros((0 if mode == "rolling" else 72, 2), dtype=np.int64)
        groups = {"base": 4, "pooled": 0, "month": 12, "rolling": 0}[mode]
        self.groups = np.zeros((groups, 72, 2), dtype=np.int64)
        self.window = deque(maxlen=4)
        self.months = {}
        self.work = Counter()
        self.peak_bytes = self.current_bytes()

    def current_bytes(self):
        return self.pooled.nbytes + self.groups.nbytes + 24 * len(self.window) + 8 * len(self.months) + self.aux.state_bytes + self.aux.pending_bytes

    def issue(self, t, block):
        from a_head import lift_joint

        q = self.aux.issue(t, block)
        if self.mode == "month":
            self.months[t] = block.month_index % 12
        if self.mode == "rolling":
            known = sum(n for _, n, _ in self.window)
            busy = sum(n for _, _, n in self.window)
            m = np.full(len(block.stamps), (busy + 1) / (known + 2), dtype=np.float64)
            self.work["rolling_blocks_read"] += len(self.window)
        else:
            prob = (self.pooled[:, 1] + 1) / (self.pooled.sum(axis=1) + 2)
            if len(self.groups):
                slot = block.month_index % 12
                if self.mode == "base":
                    slot //= 3
                counts = self.groups[slot]
                prob = (counts[:, 1] + 32 * prob) / (counts.sum(axis=1) + 32)
            m = prob[block.cells]
            self.work.update(pooled_cell_estimates=72, grouped_cell_estimates=72 * bool(len(self.groups)))
        self.work.update(issued_blocks=1, issued_hours=len(m), lifted_joint_values=q.size)
        self.peak_bytes = max(self.peak_bytes, self.current_bytes())
        return Issued(q, m, lift_joint(q, m))

    def release(self, t, y):
        _, cells = self.aux.pending[t]
        north = y[:, 0]
        known = north >= 0
        busy = int(np.count_nonzero(north == 1))
        count = int(np.count_nonzero(known))
        if self.mode == "rolling":
            self.window.append((int(t), count, busy))
        else:
            delta = np.bincount(2 * cells[known].astype(np.int64) + north[known], minlength=144).reshape(72, 2)
            self.pooled += delta
            if len(self.groups):
                slot = (self.aux.pending[t][0] if self.mode == "base" else self.months.pop(t))
                self.groups[slot] += delta
        receipt = self.aux.release(t, y)
        self.work.update(releases=1, arrived_hours=len(y), north_updates=count, north_busy=busy,
                         north_missing=len(y) - count)
        self.peak_bytes = max(self.peak_bytes, self.current_bytes())
        return dict(**receipt, north_known=count, north_busy=busy)

    def accounting(self):
        return dict(mode=self.mode, work=dict(self.work), current_numeric_bytes=self.current_bytes(),
                    peak_numeric_bytes=self.peak_bytes, rolling_window=list(self.window),
                    pending_origins=list(self.aux.pending), auxiliary=self.aux.accounting())
