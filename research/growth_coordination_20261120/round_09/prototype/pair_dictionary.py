"""Classify interactions on a complete route grid without consuming observations or labels.

build_dictionary(width, feasible_by_route) returns ordered pair tuples and a
deterministic JSON receipt. independent_cube(width, routes) is an analytic
shortcut for the full independent binary cube on EACH supplied route.
incremental_rank(bits, served_pairs) rechecks novelty against earlier admissions.
"""
from itertools import combinations
from math import gcd
from numbers import Integral
from time import perf_counter_ns
import hashlib
import sys
import tracemalloc

import numpy as np
from scipy.linalg import qr
from sympy import ZZ
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.exceptions import DMNonInvertibleMatrixError


REDUNDANT_BELOW = 1e-10
NOVEL_ABOVE = 1e-8
BLOCK_PAIRS = 32


def _width(j):
    if isinstance(j, (bool, np.bool_)) or not isinstance(j, Integral) or j < 2:
        raise ValueError("expected integer width of at least two")
    return int(j)


def _route_ids(routes):
    ids = tuple(routes)
    if (not ids or any(isinstance(x, (bool, np.bool_)) or not isinstance(x, Integral) for x in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("expected distinct integer route IDs")
    return tuple(sorted(map(int, ids)))


def _signs(raw, j):
    x = np.asarray(raw)
    if x.ndim != 2 or x.shape[1] != j or not x.shape[0]:
        raise ValueError("expected a nonempty complete route grid with shape (N,width)")
    if np.all((x == 0) | (x == 1)):
        return 2*x.astype(np.int8) - 1
    if np.all((x == -1) | (x == 1)):
        return x.astype(np.int8, copy=False)
    raise ValueError("grid must contain binary 0/1 or signed -1/+1 values")


def _dm(a):
    return DomainMatrix.from_list(a.tolist(), ZZ)


class _Span:
    def __init__(self, design):
        x = np.asarray(design, dtype=np.int64)
        self.n, self.d = x.shape
        # With +/-1 entries, every int64 Gram entry is bounded by row count.
        gram = x.T @ x
        _, _, pivots = _dm(gram).rref_den(method="FF")
        self.pivots = list(pivots)
        self.rank = len(pivots)
        b = x[:, self.pivots]
        # A rationally invertible submatrix determines the unique candidate
        # coefficients in the pivot-column basis. QR selects its rows only.
        _, _, rows = qr(b.T, mode="economic", pivoting=True, check_finite=False)
        self.rows = rows[:self.rank]
        try:
            inverse, den = _dm(b[self.rows]).inv_den()
        except DMNonInvertibleMatrixError:
            _, _, ix = _dm(b.T).rref_den(method="FF")
            self.rows = np.asarray(ix, dtype=np.intp)
            inverse, den = _dm(b[self.rows]).inv_den()
        coeff = [[int(q) for q in row] for row in inverse.to_list()]
        den = int(den)
        common = gcd(den, *(v for row in coeff for v in row))
        factor = common if den > 0 else -common
        self.den = den//factor
        coeff = [[v//factor for v in row] for row in coeff]
        # Exact int64 products are safe only under this worst-case bound.
        cap = np.iinfo(np.int64).max
        bound = sum(sum(abs(v) for v in row) for row in coeff)
        dtype = np.int64 if max(self.den, bound) <= cap else object
        self.inverse_num = np.asarray(coeff, dtype=dtype)
        self.basis = b.astype(dtype, copy=False)
        u, s, _ = np.linalg.svd(x.astype(float), full_matrices=False)
        self.rank_tol = float(s[0]*max(x.shape)*np.finfo(float).eps)
        self.numeric_rank = int(np.count_nonzero(s > self.rank_tol))
        self.near_rank_cutoff = [float(v) for v in s if self.rank_tol/10 <= v <= 10*self.rank_tol]
        self.q = u[:, :self.numeric_rank]

    def check(self, terms):
        """Return projection statistics and independent exact certificates."""
        vals = terms.astype(float)
        error = vals - self.q @ (self.q.T @ vals)
        residual = np.linalg.norm(error, axis=0) / np.sqrt(self.n)
        witnesses = np.argmax(np.abs(error), axis=0)
        numerators = self.inverse_num @ terms[self.rows]
        results = []
        for k, r in enumerate(residual):
            v = terms[:, k]
            num = numerators[:, k]
            witness = int(witnesses[k])
            exact = int(self.basis[witness] @ num) == self.den*int(v[witness])
            checked = 1
            if exact:
                # Verify all rows before excluding anything. At large integer
                # scales avoid overflowing the right-hand side's int8 dtype.
                left = self.basis @ num
                unequal = np.flatnonzero(left != v.astype(self.basis.dtype)*self.den)
                exact = not len(unequal)
                checked += self.n
                if not exact:
                    witness = int(unequal[0])
            if r < REDUNDANT_BELOW and exact:
                status = "redundant"
            elif r > NOVEL_ABOVE and not exact and self.numeric_rank == self.rank:
                status = "novel"
            else:
                status = "ambiguous"
            item = {"status": status, "rms_residual": float(r), "exactly_in_span": exact,
                    "exact_rows_checked": checked}
            if exact:
                nonzero = [(c, int(t)) for c, t in zip(self.pivots, num, strict=True) if t]
                common = gcd(self.den, *(t for _,t in nonzero))
                item["identity"] = {"denominator": self.den//common,
                                    "numerators": [[c, t//common] for c,t in nonzero]}
            else:
                item["witness_row"] = witness
            results.append(item)
        return results

    def info(self):
        return {"main_rank": self.rank, "svd_rank": self.numeric_rank,
                "svd_cutoff": self.rank_tol, "singular_values_within_factor_ten": self.near_rank_cutoff,
                "basis_columns": self.pivots, "certificate_rows": self.rows.tolist(),
                "integer_mode": "arbitrary_precision" if self.basis.dtype == object else "bounded_int64"}


def _design(signs):
    return np.column_stack((np.ones(len(signs), dtype=np.int8), signs))


def _payload_bytes(allowed):
    """Candidate-index payload if packed as native pointer-sized signed pairs."""
    return sum(2*len(pairs)*np.dtype(np.intp).itemsize for pairs in allowed.values())


def _tuple_bytes(allowed):
    seen = set()
    def size(x):
        if id(x) in seen:
            return 0
        seen.add(id(x))
        total = sys.getsizeof(x)
        if isinstance(x, tuple):
            total += sum(size(v) for v in x)
        elif isinstance(x, dict):
            total += sum(size(k)+size(v) for k,v in x.items())
        return total
    return size(allowed)


def _build(width, feasible_by_route):
    j = _width(width)
    routes = _route_ids(feasible_by_route)
    candidates = list(combinations(range(j), 2))
    allowed, reports = {}, {}
    for route in routes:
        signs = _signs(feasible_by_route[route], j)
        span = _Span(_design(signs))
        keep = []
        rejected, ambiguous = [], []
        novel_residuals = []
        exact_rows = 0
        for start in range(0, len(candidates), BLOCK_PAIRS):
            block = candidates[start:start+BLOCK_PAIRS]
            i, k = zip(*block)
            terms = signs[:, i]*signs[:, k]
            for pair, check in zip(block, span.check(terms), strict=True):
                exact_rows += check["exact_rows_checked"]
                if check["status"] == "redundant":
                    rejected.append({"pair": list(pair), **check})
                else:
                    keep.append(pair)
                    if check["status"] == "ambiguous":
                        ambiguous.append({"pair": list(pair), **check})
                    else:
                        novel_residuals.append(check["rms_residual"])
        allowed[route] = tuple(keep)
        reports[str(route)] = {**span.info(), "grid_rows": len(signs),
                               "signed_grid_sha256": hashlib.sha256(signs.tobytes()).hexdigest(),
                               "raw_pairs": len(candidates), "allowed_count": len(keep),
                               "redundant_count": len(rejected), "ambiguous_count": len(ambiguous),
                               "redundant": rejected, "ambiguous_retained": ambiguous,
                               "minimum_novel_residual": min(novel_residuals, default=None),
                               "maximum_redundant_residual": max((x["rms_residual"] for x in rejected), default=None),
                               "construction_pair_products": len(signs)*len(candidates),
                               "exact_identity_or_witness_rows_checked": exact_rows,
                               "max_columns_in_projection_batch": min(len(candidates), BLOCK_PAIRS)}
    return allowed, {"method": "complete supplied feasible grids; exact integer exclusion certificates",
                     "width": j, "rms_redundant_below": REDUNDANT_BELOW, "rms_novel_above": NOVEL_ABOVE,
                     "rank_cutoff_rule": "max(N,D) * largest singular value * float64 epsilon",
                     "certificate_column_order": "intercept at 0, signed main j at j+1",
                     "routes": reports, "packed_candidate_id_bytes": _payload_bytes(allowed),
                     "returned_candidate_graph_bytes": _tuple_bytes(allowed)}


def build_dictionary(width, feasible_by_route, *, profile=False):
    """Classify each pair against the route's main design; retain ambiguous pairs.

    Pass only complete feasible, pre-outcome grids. profile=True starts a
    temporary tracemalloc session; use this option outside the replay timer.
    """
    if not profile:
        return _build(width, feasible_by_route)
    if tracemalloc.is_tracing():
        raise ValueError("profile=True needs a separate tracemalloc session")
    start = perf_counter_ns()
    tracemalloc.start()
    try:
        allowed, report = _build(width, feasible_by_route)
        current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    report["profile"] = {"elapsed_ns_with_tracing": perf_counter_ns()-start,
                         "traced_current_bytes": current, "traced_peak_bytes": peak,
                         "peak_minus_current_bytes": peak-current,
                         "scope": "Allocations during classification plus returned tuples and receipt. "
                                  "Excludes caller-owned input, native library scratch untracked by Python, and RSS."}
    return allowed, report


def independent_cube(width, routes):
    """Each degree-two Walsh monomial has unit RMS distance from all main effects."""
    j = _width(width)
    ids = _route_ids(routes)
    pairs = tuple(combinations(range(j), 2))
    allowed = dict.fromkeys(ids, pairs)
    return allowed, {"method": "Walsh orthogonality on the full independent signed cube",
                     "width": j, "routes": {str(r): {"grid_rows": 2**j, "main_rank": j+1,
                     "raw_pairs": len(pairs), "allowed_count": len(pairs), "redundant_count": 0,
                     "ambiguous_count": 0, "minimum_novel_residual": 1.,
                     "construction_pair_products": 0} for r in ids},
                     "packed_candidate_id_bytes": _payload_bytes(allowed),
                     "returned_candidate_graph_bytes": _tuple_bytes(allowed)}


def incremental_rank(bits, served_pairs):
    """Exact rank change from each admission, in order, on the supplied complete grid."""
    raw = np.asarray(bits)
    if raw.ndim != 2:
        raise ValueError("expected a complete route grid")
    width = _width(raw.shape[1])
    signs = _signs(raw, width)
    design = _design(signs)
    span = _Span(design)
    main_rank = span.rank
    terms = []
    for pair in served_pairs:
        i, j = pair
        if (any(not isinstance(v, Integral) or isinstance(v, (bool,np.bool_)) for v in (i,j))
                or not 0 <= i < j < width):
            raise ValueError("expected feature pair 0 <= i < j < width")
        term = signs[:,i]*signs[:,j]
        checked = span.check(term[:,None])[0]
        delta = int(not checked["exactly_in_span"])
        rec = {"pair": [int(i),int(j)], "rank_before": span.rank, "rank_increase": delta,
               "rank_after": span.rank+delta, **checked}
        terms.append(rec)
        design = np.column_stack((design, term))
        span = _Span(design)
        if span.rank != rec["rank_after"]:
            raise ArithmeticError("augmented exact rank disagrees with the independent certificate")
    return {"grid_rows": len(signs), "main_rank": main_rank, "final_rank": span.rank,
            "independent_directions_added": span.rank-main_rank, "terms": terms}
