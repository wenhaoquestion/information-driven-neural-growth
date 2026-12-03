"""Fixed comparators for scheduled search, using the original numerical heads.

make_baseline(name, warm_tree, warm_rows) accepts chronological (pre-update base,
binary bits, label) warm triples. forecast(base, bits) returns a pre-label
probability and ticket; update(base, bits, label, ticket) learns once.
accounting(visits_by_route) derives work outside the numerical timers.
"""

from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np


COORD = Path(__file__).resolve().parents[2]
# The historical modules manipulate sys.path for their standalone entry points.
# Restore the caller's module resolution after acquiring the original classes.
_paths = sys.path.copy()
try:
    sys.path[:0] = [str(COORD / "round_06/checks"), str(COORD / "round_03/checks"),
                    str(COORD / "round_06/prototype")]
    from fixed_bank import FixedBank
    from fixed_additive import FixedFour
    from cost_bank import _best_warm_ids
finally:
    sys.path[:] = _paths


NAMES = ("fixed3", "fixed4", "full", "fixed3_share", "fixed4_share", "full_share", "additive")
BLOCK = 64
SHARE = .05


def _depths(nodes):
    depths = {}
    stack = [(0, 0)]
    while stack:
        node, depth = stack.pop()
        entry = nodes[node]
        if isinstance(entry, tuple):
            _, left = entry
            stack.extend(((left, depth + 1), (left + 1, depth + 1)))
        else:
            depths[node] = depth
    return depths


class CompactBank:
    """Project each reached warm leaf onto K resident bits, then call FixedBank."""

    def __init__(self, warm, k):
        self.routers = {i: n for i, n in enumerate(warm.nodes) if isinstance(n, tuple)}
        self.ids = {}
        self.heads = {}
        # All 1-leaf views share their read-only helpers.
        self.features = np.arange(k)
        self.offsets = np.arange(-2., 3.)
        for i, node in enumerate(warm.nodes):
            if i in self.routers:
                continue
            ids = _best_warm_ids(node.searches, k)
            view = SimpleNamespace(j=k, nodes=(SimpleNamespace(weights=node.weights,
                                    searches=node.searches[ids]),))
            head = FixedBank(view)
            head.features = self.features
            head.offsets = self.offsets
            self.heads[i] = head
            self.ids[i] = ids
        self.banks = {i: h.banks[0] for i, h in self.heads.items()}

    def forecast(self, base, bits):
        node = 0
        while node in self.routers:
            j, left = self.routers[node]
            node = left + int(bits[j])
        selected = [bits[j] for j in self.ids[node]]
        p, ticket = self.heads[node].forecast(base, selected)
        return p, (node, ticket)

    def update(self, base, y, ticket):
        node, sub_ticket = ticket
        self.heads[node].update(base, y, sub_ticket)


class Baseline:
    def __init__(self, name, warm_tree, warm_rows):
        if name not in NAMES:
            raise ValueError(f"unknown baseline {name!r}")
        self.name = name
        self.j = warm_tree.j
        self.share = name.endswith("_share")
        self.additive = name == "additive"
        kind = name.removesuffix("_share")
        self.depths = _depths(warm_tree.nodes)
        self.warm_n = len(warm_rows)
        self.clocks = None
        if self.additive:
            self.k = 4
            self.model = FixedFour(warm_tree, warm_rows)
            self.forecast = self.model.forecast
            self.native_update = self.update = self.model.update
            return
        self.k = self.j if kind == "full" else int(kind[-1])
        if self.k > self.j:
            raise ValueError("requested more residents than dictionary features")
        self.model = FixedBank(warm_tree) if kind == "full" else CompactBank(warm_tree, self.k)
        self.forecast = self.model.forecast
        if self.share:
            self.clocks = np.zeros(len(warm_tree.nodes), dtype=np.int64)
            self.native_update = self._shared_update
        else:
            self.native_update = self.model.update

    def _shared_update(self, base, y, ticket):
        self.model.update(base, y, ticket)
        route = ticket[0]
        self.clocks[route] += 1
        if self.clocks[route] % BLOCK == 0:
            weights = self.model.banks[route].log_odds
            posterior = np.exp(weights - weights.max())
            posterior *= (1 - SHARE) / posterior.sum()
            posterior[0] += SHARE / 2
            posterior[1:] += SHARE / (2 * self.k)
            np.log(posterior, out=weights)

    def update(self, base, bits, y, ticket):
        # Native bank updates consume the sides captured by their forecast.
        self.native_update(base, y, ticket)

    def accounting(self, visits_by_route):
        """Cumulative work for exactly one forecast and update per supplied route visit."""
        counts = {int(i): int(n) for i, n in visits_by_route.items()}
        if counts.keys()-self.depths.keys() or any(n < 0 for n in counts.values()):
            raise ValueError("invalid deployment route counts")
        n = sum(counts.values())
        depth_work = sum(self.depths[i]*v for i, v in counts.items())
        leaves = len(self.depths)
        k = self.k
        compact = isinstance(self.model, CompactBank)
        clocks_bytes = self.clocks.nbytes if self.share else 0
        if self.share and any(int(self.clocks[i]) != counts.get(i, 0) for i in self.depths):
            raise ValueError("periodic sharing clocks differ from supplied route visits")
        if self.additive:
            ids = {str(i): list(v.indices) for i, v in self.model.heads.items()}
            buffers = sum(len(a)*a.itemsize for v in self.model.heads.values()
                          for a in (v.indices, v.state))
        else:
            ids = {str(i): self.model.ids[i].tolist() if compact else list(range(self.j))
                   for i in self.depths}
            buffers = (self.model.offsets.nbytes + self.model.features.nbytes
                       + sum(a.nbytes for b in self.model.banks.values()
                             for a in (b.incumbent, b.sides, b.log_odds)))
            if compact:
                buffers += sum(a.nbytes for a in self.model.ids.values())
        bank_calls = 0 if self.additive else n
        additive_calls = n if self.additive else 0
        # FixedFour materializes a float64 (rows, J) signed design one route
        # at a time. At least one route has ceil(warm_n / leaves) rows.
        workspace_bound = 8 * self.j * ((self.warm_n + leaves - 1) // leaves) if self.additive else 0
        if compact:
            # logaddexp reduces five offsets into two per-candidate float64 values.
            workspace_bound = 16 * self.j
        return {
            "mode": self.name, "periodic_fixed_share": self.share, "additive_logit_correction": self.additive,
            "forecast_calls": n, "update_calls": n, "selected": ids,
            "residents_per_route": k if not self.additive else 0, "selected_bits_per_route": k,
            "candidate_forecasts": k*bank_calls, "candidate_updates": k*bank_calls,
            "candidate_pairs": k*bank_calls, "resident_pairs": k*bank_calls, "shadow_pairs": 0,
            "served_candidate_forecasts": k*bank_calls, "served_candidate_updates": k*bank_calls,
            "proposal_forecasts": 0, "proposal_updates": 0, "proposal_reviews": 0, "promotions": 0,
            "incumbent_forecasts": bank_calls, "incumbent_updates": bank_calls,
            "candidate_offset_forecast_terms": 5*k*bank_calls,
            "candidate_offset_weight_updates": 5*k*bank_calls,
            "incumbent_offset_forecast_terms": 5*bank_calls, "incumbent_offset_weight_updates": 5*bank_calls,
            "offset_weight_updates": 5*(k+1)*bank_calls, "mixture_score_updates": (k+1)*bank_calls,
            "forecast_selected_bit_reads": k*n, "update_selected_bit_reads": k*additive_calls,
            "forecast_route_bit_reads": depth_work,
            "update_route_bit_reads": depth_work if self.additive else 0,
            "raw_input_feature_reads": k*(n+additive_calls)+depth_work*(1+int(self.additive)),
            "cached_candidate_side_reads_at_update": k*bank_calls,
            "additive_slope_updates": 4*additive_calls, "additive_bias_updates": additive_calls,
            "additive_common_accumulator_updates": additive_calls, "additive_dot_product_terms": 4*additive_calls,
            "share_boundaries": sum(v // BLOCK for v in counts.values()) if self.share else 0,
            "state_array_bytes": buffers+clocks_bytes, "peak_state_array_bytes": buffers+clocks_bytes,
            "share_clock_array_bytes": clocks_bytes, "warm_route_count": leaves,
            "bytes_scope": "Persistent numeric index, expert, model-weight and route clock buffers. "
                           "Routing tuples, Python objects, tuning/solver transient arrays and FTRL excluded.",
            "commission": {
                "selection_workspace_bytes_lower_bound": workspace_bound,
                "workspace_scope": "Lower bound for selection: compact counts one 2×J float64 "
                    "likelihood table, additive counts one signed largest-route design using "
                    "ceil(total warm rows / routes), and full performs no selection. "
                    "Peak solver temporaries and warm-input storage are unmeasured.",
                "warm_dense_signed_design_bytes_across_routes": 8*self.j*self.warm_n if self.additive else 0,
                "ranked_candidates": leaves*self.j if compact else 0,
                "candidate_warm_offset_entries_ranked": leaves*self.j*10 if compact else 0,
                "warm_candidate_selection_scan_entries": leaves*self.j*k if compact else 0,
                "warm_incumbent_offset_values_retained": 5*leaves if not self.additive else 0,
                "warm_candidate_side_values_retained": 10*leaves*k if not self.additive else 0,
                "additive_selection_rows": self.warm_n if self.additive else 0,
                "additive_warm_dictionary_input_values": self.warm_n*self.j if self.additive else 0,
                "additive_ridge_selection_rounds": 4*leaves if self.additive else 0,
                "additive_warm_score_vector_entries": 4*leaves*self.j if self.additive else 0,
                "additive_warm_label_updates_after_selection": self.warm_n if self.additive else 0,
                "additive_warm_slope_updates_after_selection": 4*self.warm_n if self.additive else 0,
            },
        }


def make_baseline(name, warm_tree, warm_rows):
    return Baseline(name, warm_tree, warm_rows)
