"""Paired Burke-Gilman direction-hour panels and three release-driven 144-cell bases."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
from zoneinfo import ZoneInfo

import numpy as np


SEATTLE = ZoneInfo("America/Los_Angeles")
CLOCK = timezone.utc
CELLS = 144
DIRECTIONS = ("north", "south")
NAMES = ("seasonal", "quarter", "cell144")
PREDICATES = (tuple(f"hour>={h}" for h in range(1, 24))
              + ("working_day", "saturday", "sunday", "northbound"))


def month_index(year, month):
    if not 1 <= month <= 12:
        raise ValueError("calendar month must be between one and twelve")
    return 12*year + month-1


def month_start(index):
    year, month = divmod(index, 12)
    return datetime(year, month+1, 1)


def fixed(array):
    array.setflags(write=False)
    return array


@dataclass(frozen=True)
class Panel:
    month_index: int
    stamps: tuple
    directions: tuple
    cells: np.ndarray
    bits: np.ndarray
    ambiguous: int
    nonexistent: int

    def accounting(self):
        intended = len(self.stamps)
        hours = intended//2
        return dict(intended=intended, intended_direction_hours=intended, intended_physical_hours=hours,
                    wall_hours=hours+self.ambiguous+self.nonexistent,
                    ambiguous_wall_hours=self.ambiguous, nonexistent_wall_hours=self.nonexistent,
                    fold_candidates_constructed=2*(hours+self.ambiguous+self.nonexistent),
                    calendar_predicate_values=27*intended, shared_hour_predicate_evaluations=26*hours,
                    direction_predicate_values=intended, cell_assignments=intended,
                    calendar_array_bytes=self.bits.nbytes+self.cells.nbytes)


def calendar_panel(index):
    wall = month_start(index)
    until = month_start(index+1)
    stamps, directions, cells, features = [], [], [], []
    ambiguous = nonexistent = 0
    while wall < until:
        candidates = {wall.replace(tzinfo=SEATTLE, fold=fold).astimezone(CLOCK) for fold in (0, 1)}
        consistent = [utc.astimezone(SEATTLE) for utc in candidates
                      if utc.astimezone(SEATTLE).replace(tzinfo=None) == wall]
        if len(consistent) == 1:
            stamp = consistent[0]
            day = stamp.weekday()
            clock_cell = 3*stamp.hour + max(0, day-4)
            hour_bits = [stamp.hour >= h for h in range(1, 24)] + [day < 5, day == 5, day == 6]
            for di, direction in enumerate(DIRECTIONS):
                stamps.append(stamp)
                directions.append(direction)
                cells.append(2*clock_cell+di)
                features.append(hour_bits+[di == 0])
        elif consistent:
            ambiguous += 1
        else:
            nonexistent += 1
        wall += timedelta(hours=1)
    return Panel(index, tuple(stamps), tuple(directions), fixed(np.asarray(cells, dtype=np.uint8)),
                 fixed(np.asarray(features, dtype=np.int8)), ambiguous, nonexistent)


@dataclass(frozen=True)
class BaseIssue:
    seasonal: np.ndarray
    quarter: np.ndarray
    cell144: np.ndarray


class CalendarBase:
    """Issue contiguous months and accept their aligned labels once, in release order.

    At issue, only counts from prior release() calls are available. The caller
    selects prompt/delayed release and retains its dated pending prediction panels.
    The int64 column pair holds valid observations and positives for each direction-specific cell.
    """

    def __init__(self):
        self.cell = np.zeros((CELLS, 2), dtype=np.int64)
        self.month = np.zeros((12, CELLS, 2), dtype=np.int64)
        self.quarter = np.zeros((4, CELLS, 2), dtype=np.int64)
        self.first = self.last_issue = self.last_release = None
        self.issued_blocks = self.issued_rows = 0
        self.released_blocks = self.released_rows = self.valid = self.positive = 0

    def issue(self, panel):
        if self.last_issue is not None and panel.month_index != self.last_issue+1:
            raise ValueError("issue months must be contiguous and unique")
        month = panel.month_index % 12
        n, s = self.cell.T
        p = (s+.5)/(n+1)
        season_n, season_s = self.month[month].T
        quarter_n, quarter_s = self.quarter[month//3].T
        prior = 32*p
        seasonal = (season_s+prior)/(season_n+32)
        quarter = (quarter_s+prior)/(quarter_n+32)
        issued = BaseIssue(fixed(seasonal[panel.cells]), fixed(quarter[panel.cells]), fixed(p[panel.cells]))
        if self.first is None:
            self.first = panel.month_index
        self.last_issue = panel.month_index
        self.issued_blocks += 1
        self.issued_rows += len(panel.stamps)
        return issued

    def release(self, panel, y):
        expected = self.first if self.last_release is None else self.last_release+1
        if expected is None or panel.month_index != expected or panel.month_index > self.last_issue:
            raise ValueError("release must settle a previously issued month once, in order")
        # The conversion visits each provided outcome once and validates before mutating counts.
        raw = list(y) if not isinstance(y, (list, tuple, np.ndarray)) else y
        if len(raw) != len(panel.stamps):
            raise ValueError("settlement length differs from intended panel")
        labels = np.empty(len(raw), dtype=np.int8)
        for j, value in enumerate(raw):
            if value is None or value == -1:
                labels[j] = -1
            elif value == 0 or value == 1:
                labels[j] = value
            else:
                raise ValueError("invalid binary settlement")
        valid = labels >= 0
        known = labels[valid]
        cells = panel.cells[valid]
        month = panel.month_index % 12
        for counts in (self.cell, self.month[month], self.quarter[month//3]):
            np.add.at(counts[:, 0], cells, 1)
            np.add.at(counts[:, 1], cells, known)
        self.released_blocks += 1
        self.released_rows += len(raw)
        self.valid += len(known)
        self.positive += int(known.sum())
        self.last_release = panel.month_index

    def history(self):
        """Diagnostics over persistent counts, outside the base forecast/update path."""
        hashes = {name: hashlib.sha256(t.astype(">i8").tobytes()).hexdigest()
                  for name, t in (("cell144", self.cell), ("seasonal", self.month), ("quarter", self.quarter))}
        return dict(through_month=self.last_release, issued_through=self.last_issue, valid=self.valid,
                    positives=self.positive, occupied_cells=int(np.count_nonzero(self.cell[:, 0])),
                    count_sha256_be_int64_n_s=hashes)

    def accounting(self):
        by_policy = {}
        for name, groups in (("seasonal", 13), ("quarter", 5), ("cell144", 1)):
            smooth = int(name != "cell144")
            by_policy[name] = dict(
                state_cells=groups*CELLS, state_array_bytes=groups*CELLS*2*8,
                release_blocks=self.released_blocks, release_case_rows=self.released_rows,
                valid_labels=self.valid, positive_labels=self.positive,
                count_additions=2*(1+smooth)*self.valid, issue_blocks=self.issued_blocks,
                issued_probabilities=self.issued_rows, cell_probability_evaluations=CELLS*self.issued_blocks,
                smoothed_probability_evaluations=smooth*CELLS*self.issued_blocks,
                probability_gathers=self.issued_rows, issue_output_bytes=8*self.issued_rows)
        size = self.cell.nbytes+self.month.nbytes+self.quarter.nbytes
        shared = dict(state_array_bytes=size, state_cells=size//16, count_additions=6*self.valid,
                      release_case_rows=self.released_rows, release_blocks=self.released_blocks,
                      label_validity_checks=self.released_rows, valid_labels=self.valid, positive_labels=self.positive,
                      issue_blocks=self.issued_blocks, intended_rows=self.issued_rows,
                      cell_probability_evaluations=CELLS*self.issued_blocks,
                      prior_multiplications=CELLS*self.issued_blocks,
                      smoothed_probability_evaluations=2*CELLS*self.issued_blocks,
                      probability_gathers=3*self.issued_rows, issue_output_bytes=24*self.issued_rows)
        return dict(state_array_bytes=size, by_policy=by_policy, shared=shared)
