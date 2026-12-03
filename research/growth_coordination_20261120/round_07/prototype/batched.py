"""Single-route chronological replay, vectorized inside immutable-roster windows."""

import numpy as np


OFFSETS = np.arange(-2., 3.)


def _block(incumbent, tables, mass, scores, selected_bits, shifted, increments, labels):
    """Compute forecast t from prefix [0,t); mutate the model only to the block endpoint.

    The possible offsets have a common base-dependent label increment. Split this
    increment between the sides that the policy actually requested. Starting each
    cumulative sum with its live table also preserves chronological addition order.
    """
    n, k = selected_bits.shape
    served = len(mass) - 1
    path = np.empty((n + 1, 1 + 2*k, 5))
    path[0, 0] = incumbent
    path[0, 1:] = tables.reshape(2*k, 5)
    path[1:, 0] = increments
    chosen = selected_bits[:, :, None]
    path[1:, 1::2] = np.where(chosen, 0., increments[:, None, :])
    path[1:, 2::2] = np.where(chosen, increments[:, None, :], 0.)
    np.cumsum(path, axis=0, out=path)

    columns = np.empty((n, 1+k), dtype=np.intp)
    columns[:, 0] = 0
    columns[:, 1:] = 1 + 2*np.arange(k)[None, :] + selected_bits
    active = path[np.arange(n)[:, None], columns]
    active -= active.max(axis=2, keepdims=True)
    np.exp(active, out=active)
    components = (active @ shifted[:, :, None])[:, :, 0] / active.sum(axis=2)
    ll = np.where(labels[:, None], np.log(components), np.log1p(-components))

    mixture = np.empty((n+1, 1+served))
    mixture[0] = mass
    mixture[1:] = ll[:, :1+served]
    np.cumsum(mixture, axis=0, out=mixture)
    mass[:] = mixture[-1]
    pre = mixture[:-1]
    pre -= pre.max(axis=1, keepdims=True)
    np.exp(pre, out=pre)
    predictions = (pre[:, None, :] @ components[:, :1+served, None])[:, 0, 0] / pre.sum(axis=1)
    if scores is not None:
        scores += ll[:, 1:].sum(axis=0)
    incumbent[:] = path[-1, 0]
    tables[:] = path[-1, 1:].reshape(k, 2, 5)
    return predictions


def _legacy_record(bank, n):
    # Mirrors the original one-leaf CostBank work contract, including the
    # public update's validation read. Its original _review counts all scans.
    w = bank._work
    k = bank.budget
    for key in ("forecast_calls", "update_calls", "incumbent_forecasts", "incumbent_updates",
                "proposal_forecasts", "proposal_updates"):
        w[key] += n
    for key in ("candidate_forecasts", "candidate_updates", "forecast_candidate_bit_reads",
                "update_candidate_bit_reads", "mixture_forecast_terms", "mixture_score_updates",
                "proposal_score_additions"):
        w[key] += n*k
    w["served_candidate_forecasts"] += n*(k-1)
    w["served_candidate_updates"] += n*(k-1)
    w["offset_weight_updates"] += n*(1+k)*5


def _inputs(bases, bits, labels, j):
    bases = np.asarray(bases, dtype=float)
    bits = np.asarray(bits)
    labels = np.asarray(labels)
    if bases.ndim != 1 or labels.shape != bases.shape or bits.shape != (len(bases), j):
        raise ValueError("expected bases[T], bits[T,J], and labels[T]")
    if np.any(~np.isfinite(bases) | (bases <= 0) | (bases >= 1)):
        raise ValueError("base forecasts must lie strictly between zero and one")
    if np.any((labels != 0) & (labels != 1)):
        raise ValueError("expected binary outcomes")
    # Each row uses its own base and, solely in the post-label update, its own
    # outcome. No feature-dependent sufficient statistic is prepared here.
    shifted = 1 / (1 + ((1-bases) / bases)[:, None] * np.exp(-OFFSETS))
    increments = labels[:, None]*OFFSETS - np.log1p(bases[:, None]*np.expm1(OFFSETS))
    return bits, labels, shifted, increments


def _selected_rows(bits, start, stop, ids):
    # Gathering only this block's resident/challenger columns is important:
    # dormant features do not receive a posterior, score, or feature read.
    selected = bits[start:stop, ids]
    if not np.all((selected == 0) | (selected == 1)):
        raise ValueError("expected binary values for queried features")
    return selected.astype(np.intp, copy=False)


def _run(warm, mode, bases, bits, labels, block):
    from search_bank import SearchBank

    if len(warm.nodes) != 1 or isinstance(warm.nodes[0], tuple):
        raise ValueError("batched replay requires a single warm route")
    model = SearchBank(warm, mode, block=block)
    bits, labels, shifted, increments = _inputs(bases, bits, labels, warm.j)
    probabilities = np.empty(len(labels))
    events = []
    gathered = 0
    legacy = mode == "legacy"
    if legacy:
        bank = model._legacy
        if not bank._probe:
            # With J=4 the original round-six bank delegates to its saturated
            # native FixedBank; there is no challenger slate to batch.
            initial = model.accounting()["selected"]["0"]
            for i, (base, row, y) in enumerate(zip(bases, bits, labels, strict=True)):
                probabilities[i], ticket = model.forecast(base, row)
                model.update(base, row, y, ticket)
            return {"probabilities": probabilities, "accounting": model.accounting(), "events": [],
                    "initial_served": initial, "final_served": list(initial),
                    "batch_source_feature_gathers": 2*len(initial)*len(labels)}
        slate = bank._slates[0]
        initial = slate.ids[:-1].tolist()
    else:
        slate = model.routes[0]
        initial = slate.ids.tolist()
    for start in range(0, len(labels), block):
        stop = min(start + block, len(labels))
        n = stop-start
        if legacy:
            ids = slate.ids
            tables = slate.sides
            mass = slate.mixture
        else:
            mass = slate.log_mass
            if slate.probe is None:
                ids, tables = slate.ids, slate.sides
            else:
                ids = np.append(slate.ids, slate.probe)
                tables = np.concatenate((slate.sides, slate.shadow[None, :, :]))
        queried = _selected_rows(bits, start, stop, ids)
        gathered += queried.size
        probabilities[start:stop] = _block(slate.incumbent, tables, mass, slate.scores,
                                           queried, shifted[start:stop], increments[start:stop],
                                           labels[start:stop])
        if legacy:
            _legacy_record(bank, n)
            slate.block_visits += n
            model._legacy_visits[0] += n
            if slate.block_visits == block:
                bank._review(0, slate)
            if bank.last_promotion and bank.last_promotion["step"] == stop:
                model.last_event = {**bank.last_promotion, "route_visit": stop}
            event = model.last_event
        else:
            if slate.probe is not None:
                slate.sides[:] = tables[:-1]
                slate.shadow[:] = tables[-1]
            model._record(0, n, True)
            model._record(0, n, False)
            model._finish(0, n)
            event = model.last_event
        if event and event["step"] == stop:
            events.append(dict(event))
    final = slate.ids[:-1].tolist() if legacy else slate.ids.tolist()
    return {"probabilities": probabilities, "accounting": model.accounting(), "events": events,
            "initial_served": initial, "final_served": final,
            "batch_source_feature_gathers": gathered}


def run_arm(warm, base, bits, labels, mode, *, block=64):
    """Study entry point with initial/final memberships and all admissions."""
    return _run(warm, mode, base, bits, labels, block)


def replay(warm, mode, bases, bits, labels, block=64):
    """Return forecast array, ordinary model accounting and chronological admissions."""
    r = _run(warm, mode, bases, bits, labels, block)
    return r["probabilities"], r["accounting"], r["events"]
