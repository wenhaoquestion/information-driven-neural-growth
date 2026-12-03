"""Rank the registered zero-, one- and two-pair states on four released blocks."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from math import fsum

import numpy as np


OFFSETS = (-1., -.5, .5, 1.)
HALF_STEPS = np.array([-2, -1, 1, 2], dtype=np.int8)
AMPLITUDES = ((1, 1), (1, 2), (2, 2))  # In half-step units.
EPS = np.finfo(np.float64).eps


@dataclass
class Block:
    dictionary: object
    q: np.ndarray
    phi: np.ndarray
    negatives: np.ndarray
    positives: np.ndarray
    shifted: np.ndarray
    empty: float
    singles: np.ndarray
    corners: tuple
    search_error: float
    direct_error: float
    cost: dict


@dataclass(frozen=True)
class Winner:
    state: tuple
    loss: float
    rounded_loss: float
    contenders: int
    ties: int
    decimal_rechecks: int
    refinement_changed: bool


class Dictionary:
    def __init__(self, pairs):
        self.pairs = tuple((int(i), int(j)) for i, j in pairs)
        if len(set(self.pairs)) != len(self.pairs) or any(i < 0 or i >= j for i, j in self.pairs):
            raise ValueError("supply distinct physical pairs with 0 <= i < j in full-ID order")
        self.indices = np.asarray(self.pairs, dtype=np.intp).reshape(-1, 2)
        self.p = len(self.pairs)
        self.left, self.right = np.triu_indices(self.p, k=1)
        self.t = len(self.left)
        self.first_double = 1 + 4 * self.p
        self.size = self.first_double + 16 * self.t
        self.cost = {"states": self.size, "physical_pairs": self.p, "distinct_pair_pairs": self.t,
                     "static_index_array_bytes": self.indices.nbytes + self.left.nbytes + self.right.nbytes}

    def rows(self, q, z, y, valid=None):
        """Use original issued probabilities and signed primitive features. Missing y is -1, NaN or None."""
        q, z, y = np.asarray(q), np.asarray(z), np.asarray(y, dtype=np.float64)
        if q.ndim != 1 or y.shape != q.shape or z.ndim != 2 or z.shape[0] != len(q):
            raise ValueError("q, z and y must have matching row counts")
        if valid is None:
            valid = (y != -1) & ~np.isnan(y)
        else:
            valid = np.asarray(valid)
            if valid.shape != q.shape or not np.isin(valid, (0, 1)).all():
                raise ValueError("invalid validity mask")
            valid = valid.astype(bool)
        if not np.isin(y[valid], (0, 1)).all():
            raise ValueError("valid labels must be zero or one")
        labels = y[valid].astype(np.int64)
        block = self.grouped(q[valid], z[valid], 1-labels, labels)
        block.cost["input_rows"] = len(y)
        return block

    def grouped(self, q, z, negative, positive):
        """One row per identical original q and signed feature pattern, with separate label counts."""
        q = np.asarray(q, dtype=np.float64)
        z = np.asarray(z)
        n0, n1 = np.asarray(negative), np.asarray(positive)
        if q.ndim != 1 or z.ndim != 2 or z.shape[0] != len(q) or n0.shape != q.shape or n1.shape != q.shape:
            raise ValueError("incompatible grouped rows")
        if self.p and z.shape[1] <= self.indices.max():
            raise ValueError("signed features omit a dictionary axis")
        for counts in (n0, n1):
            if (not np.issubdtype(counts.dtype, np.integer) and counts.size) or (counts < 0).any():
                raise ValueError("supply nonnegative integer counts")
        used = (n0 > 0) | (n1 > 0)
        q, z = q[used], z[used]
        if not ((q > 0) & (q < 1)).all() or not np.isin(z, (-1, 1)).all():
            raise ValueError("counted rows require interior q and signed features")
        n0, n1 = n0[used].astype(np.int64), n1[used].astype(np.int64)
        z = z.astype(np.int8, copy=False)
        phi = z[:, self.indices[:, 0]] * z[:, self.indices[:, 1]]
        x = phi.astype(np.float64)
        h = np.log(q) - np.log1p(-q)
        values = h[:, None] + np.arange(-4, 5) / 2
        shifted = n0[:, None] * np.logaddexp(0., values) + n1[:, None] * np.logaddexp(0., -values)
        empty = float(shifted[:, 4].sum())
        singles = np.empty((self.p, 4))
        for k in (2, 3):
            step = HALF_STEPS[k]
            pos, neg = shifted[:, 4+step], shifted[:, 4-step]
            mean = (pos+neg).sum() * .5
            slope = ((pos-neg) * .5) @ x
            singles[:, k] = mean + slope
            singles[:, 3-k] = mean - slope

        corners = []
        for a, b in AMPLITUDES:
            pp, pn = shifted[:, 4+a+b], shifted[:, 4+a-b]
            np_, nn = shifted[:, 4-a+b], shifted[:, 4-a-b]
            constant = float(((pp+pn+np_+nn) * .25).sum())
            first = ((pp+pn-np_-nn) * .25) @ x
            second = ((pp-pn+np_-nn) * .25) @ x
            interaction = (pp-pn-np_+nn) * .25
            gram = x.T @ (interaction[:, None] * x)
            corners.append((constant, first, second, gram[self.left, self.right]))
        maximum = float(np.sum((n0+n1) * (3 + np.abs(h))))
        # Deliberately broad absolute band for corner/sum/Gram roundoff and direct comparisons.
        search_error = 64 * EPS * (len(q)+8) * (maximum+1)
        direct_error = 12 * EPS * (maximum+1)
        arrays = [q, phi, n0, n1, shifted, singles, *(array for c in corners for array in c[1:])]
        cost = dict(input_rows=len(used), counted_groups=len(q), valid_rows=int(n0.sum()+n1.sum()),
                    physical_pair_products=len(q)*self.p, shifted_logloss_values=18*len(q),
                    projection_dot_terms=8*len(q)*self.p, gram_dot_terms=3*len(q)*self.p**2,
                    retained_numeric_array_bytes=sum(v.nbytes for v in arrays),
                    gram_result_bytes=8*self.p**2, float_sign_matrix_bytes=x.nbytes)
        return Block(self, q, phi, n0, n1, shifted, empty, singles, tuple(corners),
                     search_error, direct_error, cost)

    def window(self, blocks):
        blocks = tuple(blocks)
        if len(blocks) != 4 or any(b.dictionary is not self for b in blocks):
            raise ValueError("supply four released blocks from this dictionary, including empty blocks")
        return Window(self, blocks)

    def encode(self, state):
        state = tuple(state)
        if len(state) > 2 or any(not isinstance(e, (int, np.integer)) or not 1 <= e < self.first_double for e in state):
            raise ValueError("expected a canonical full-ID tuple with up to two entries")
        if len(state) <= 1:
            return int(state[0]) if state else 0
        (i, a), (j, b) = (divmod(int(e)-1, 4) for e in state)
        if i >= j:
            raise ValueError("two entries must be sorted and use distinct physical pairs")
        triangle = i * (2*self.p-i-1)//2 + j-i-1
        return self.first_double + (4*a+b)*self.t + triangle

    def decode(self, index):
        if index < self.first_double:
            return (int(index),) if index else ()
        coeff, pair = divmod(int(index)-self.first_double, self.t)
        return (1+4*int(self.left[pair])+coeff//4, 1+4*int(self.right[pair])+coeff%4)

    def neighborhood(self, state):
        self.encode(state)
        if not state:
            return np.arange(self.first_double)
        entries = np.arange(1, self.first_double)
        keep = [np.arange(self.first_double)] if len(state) == 1 else [np.asarray(state)]
        for entry in state:
            i, a = divmod(int(entry)-1, 4)
            others = entries[(entries-1)//4 != i]
            j, b = np.divmod(others-1, 4)
            lo, hi = np.minimum(i, j), np.maximum(i, j)
            triangle = lo*(2*self.p-lo-1)//2 + hi-lo-1
            coeff = np.where(i < j, 4*a+b, 4*b+a)
            keep.append(self.first_double + coeff*self.t + triangle)
        return np.unique(np.concatenate(keep))


class Window:
    def __init__(self, dictionary, blocks):
        self.dictionary = d = dictionary
        self.blocks = blocks
        self.scores = np.empty(d.size)
        self.scores[0] = fsum(b.empty for b in blocks)
        self.scores[1:d.first_double] = sum(b.singles for b in blocks).ravel()
        self.groups = sum(len(b.q) for b in blocks)
        self.band = sum(b.search_error for b in blocks)
        self.direct_error = sum(b.direct_error for b in blocks)
        cube = self.scores[d.first_double:].reshape(4, 4, d.t)
        projections = []
        for k in range(3):
            projections.append(tuple(sum(b.corners[k][c] for b in blocks) for c in range(4)))
        for a, da in enumerate(HALF_STEPS):
            for b, db in enumerate(HALF_STEPS):
                u, v = abs(int(da)), abs(int(db))
                index = AMPLITUDES.index(tuple(sorted((u,v))))
                const, first, second, gram = projections[index]
                if u > v:
                    first, second = second, first
                sa, sb = int(np.sign(da)), int(np.sign(db))
                cube[a, b] = const + sa*first[d.left] + sb*second[d.right] + sa*sb*gram
        self._decimal_table = {}
        self.cost = dict(states=d.size, counted_groups=self.groups,
                         valid_rows=sum(b.cost["valid_rows"] for b in blocks),
                         resident_score_array_bytes=self.scores.nbytes,
                         retained_block_numeric_array_bytes=sum(b.cost["retained_numeric_array_bytes"] for b in blocks),
                         ranking_candidates_seen=0, direct_state_group_lookups=0, unique_decimal_cells=0)

    def fast_loss(self, state):
        return float(self.scores[self.dictionary.encode(state)])

    def _offsets(self, block, state):
        offsets = np.full(len(block.q), 4, dtype=np.int8)
        for entry in state:
            pair, coeff = divmod(int(entry)-1, 4)
            offsets += HALF_STEPS[coeff] * block.phi[:, pair]
        return offsets

    def loss(self, state):
        self.dictionary.encode(state)
        self.cost["direct_state_group_lookups"] += self.groups
        return fsum(value for b in self.blocks for value in b.shifted[np.arange(len(b.q)), self._offsets(b, state)])

    def _decimal_loss(self, state):
        # Reuse q/offset log values on the rare binary64 rounding-boundary path.
        with localcontext() as ctx:
            ctx.prec = 60
            total = Decimal(0)
            for b in self.blocks:
                for q, idx, n0, n1 in zip(b.q, self._offsets(b, state), b.negatives, b.positives, strict=True):
                    key = (float(q), int(idx))
                    if key not in self._decimal_table:
                        prob = Decimal.from_float(key[0])
                        eta = (prob/(1-prob)).ln() + Decimal(key[1]-4)/2
                        self._decimal_table[key] = ((1+eta.exp()).ln(), (1+(-eta).exp()).ln())
                    negative, positive = self._decimal_table[key]
                    total += int(n0)*negative + int(n1)*positive
            self.cost["unique_decimal_cells"] = len(self._decimal_table)
            return float(total.quantize(Decimal("0.0000000001"), rounding=ROUND_HALF_EVEN))

    def _rounded(self, state, direct):
        scaled = direct * 1e10
        boundary_distance = abs(scaled - np.floor(scaled) - .5) * 1e-10
        if boundary_distance <= self.direct_error + EPS * abs(direct):
            return self._decimal_loss(state), True
        return round(direct, 10), False

    def rounded_loss(self, state):
        return self._rounded(state, self.loss(state))[0]

    def best(self, incumbent=None):
        d = self.dictionary
        ids = None if incumbent is None else d.neighborhood(tuple(incumbent))
        scores = self.scores if ids is None else self.scores[ids]
        self.cost["ranking_candidates_seen"] += len(scores)
        if not self.groups:
            state = () if ids is None or 0 in ids else min((d.decode(i) for i in ids), key=lambda s: (len(s), s))
            return Winner(state, 0., 0., len(scores), len(scores), 0, False)
        lowest = scores.min()
        near = np.flatnonzero(scores <= lowest + 2*self.band + 1.01e-10)
        if ids is not None:
            near = ids[near]
        provisional, best_key = None, None
        ties = rechecks = 0
        for index in near:
            state = d.decode(index)
            order = (len(state), state)
            fast_key = (round(float(self.scores[index]), 10), *order)
            if provisional is None or fast_key < provisional:
                provisional = fast_key
            direct = self.loss(state)
            rounded, checked = self._rounded(state, direct)
            rechecks += checked
            key = (rounded, *order)
            if best_key is None or rounded < best_key[0]:
                ties = 0
            if best_key is None or rounded <= best_key[0]:
                ties += 1
            if best_key is None or key < best_key:
                best_key, winner_loss = key, direct
        return Winner(best_key[2], winner_loss, best_key[0], len(near), ties, rechecks,
                      provisional[2] != best_key[2])
