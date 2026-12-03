"""Compare two search calendars at the same externally fixed rate of posterior sharing."""
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "round_06/checks"), str(HERE.parent / "prototype")]
from lead_blocks import commission
from search_bank import SearchBank


class ShareEveryBlock(SearchBank):
    """Keep the registered share on actual reviews, adding it at other block closes."""
    def _finish(self, route, n):
        state = self.routes[route]
        idle_close = state.probe is None and (state.visits + n) % self.block == 0
        super()._finish(route, n)
        if idle_close:
            self._transition(state)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(name):
    warm, grouped = commission(name)
    report = {}
    for schedule in ("dense", "square"):
        bank = ShareEveryBlock(warm, schedule + "_share")
        losses, probabilities, events = [], hashlib.sha256(), defaultdict(list)
        for node, rows in sorted(grouped.items()):
            for t, (stamp, q, bits, y) in enumerate(rows, start=1):
                p, ticket = bank.forecast(q, bits)
                if ticket.route != node:
                    raise ValueError("warm-route reconstruction mismatch")
                probabilities.update(struct.pack(">d", p))
                losses.append(-math.log(p) if y else -math.log1p(-p))
                bank.update(q, bits, y, ticket)
                event = bank.last_event
                if event and event["route"] == node and event["route_visit"] == t:
                    events[node].append(dict(t=t, timestamp=stamp, incoming=event["incoming"], outgoing=event["outgoing"]))
        a = bank.accounting()
        n = sum(map(len,grouped.values()))
        expected = sum(len(rows)//bank.block for rows in grouped.values())
        assert a["share_transitions"] == expected
        assert a["proposal_forecasts"] == a["proposal_updates"]
        assert a["candidate_forecasts"] == a["candidate_updates"] == 3*n+a["proposal_forecasts"]
        assert sum(map(len, events.values())) == a["promotions"]
        report[schedule] = dict(
            loss_nats=math.fsum(losses), probability_digest_in_route_order=probabilities.hexdigest(),
            candidate_forecasts=a["candidate_forecasts"], candidate_updates=a["candidate_updates"],
            shadow_pairs=a["proposal_updates"], reviews=a["proposal_reviews"],
            share_transitions=expected, extra_idle_transitions=expected-a["proposal_reviews"],
            admissions=dict(events))
    dense, square = report["dense"], report["square"]
    if name == "air":
        assert dense == square
    return dict(cases=n, warm_routes=len(grouped), arms=report,
                square_minus_dense_nats=square["loss_nats"]-dense["loss_nats"],
                dense_minus_square_candidate_pairs=dense["candidate_updates"]-square["candidate_updates"])


if __name__ == "__main__":
    streams = {k:run(k) for k in ("i94","beijing","jc","air")}
    receipts = {p.name:digest(p) for p in (Path(__file__),HERE/"common_clock_protocol.md",
                                           HERE.parent/"prototype/search_bank.py")}
    record = {"sha256":receipts, "streams":streams}
    (HERE/"common_clock.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    for k,s in streams.items():
        print(k, s["square_minus_dense_nats"], s["dense_minus_square_candidate_pairs"],
              s["arms"]["dense"]["share_transitions"], flush=True)
