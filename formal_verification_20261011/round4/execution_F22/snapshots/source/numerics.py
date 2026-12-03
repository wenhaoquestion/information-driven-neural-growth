"""Checked float64 primitives for R04-E03; no data loader or experiment entrypoint.

Arithmetic order follows the bound round2 source. Extra checks intentionally
change exception timing, not the finite transition. Every public numerical
call must be wrapped by the engine's durable reservation; this module neither
grants a rollout clearance nor catches a numerical failure as a rejection.
"""
from __future__ import annotations

import copy
import hashlib
import math
from pathlib import Path

import numpy as np


SOURCE_BINDINGS = {
    "experiment_line_20261011/round2/code/controller.py": "d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe",
    "experiment_line_20261011/round2/stage_a/code/cached_rank.py": "e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9",
    "experiment_line_20261011/round2/stage_a/code/adaptive_original.py": "f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849",
}
KEYS = ("w", "b", "v", "c")
GROUPS = ("p", "m", "v", "age")
REQUIRED_NUMPY_VERSION = "2.3.5"


def verify_source_bindings(project=None):
    if np.__version__ != REQUIRED_NUMPY_VERSION:
        raise RuntimeError("Unreviewed NumPy runtime: " + np.__version__)
    project = Path(project) if project else Path(__file__).resolve().parents[3]
    for rel, expected in SOURCE_BINDINGS.items():
        if hashlib.sha256((project / rel).read_bytes()).hexdigest() != expected:
            raise RuntimeError("Source binding mismatch: " + rel)
    return dict(SOURCE_BINDINGS)


def _finite(a, label):
    if not np.isfinite(a).all():
        raise FloatingPointError("Nonfinite " + label)
    return a


def _nonnegative(a, label):
    if not np.greater_equal(a, 0).all():
        raise FloatingPointError("Negative " + label)
    return a


def _positive(a, label):
    if not np.greater(a, 0).all():
        raise FloatingPointError("Nonpositive " + label)
    return a


def _integer(x, label, minimum=0):
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, (int, np.integer)) or x < minimum:
        raise ValueError("Invalid integer " + label)
    return int(x)


def _array(a, shape, dtype, label):
    if not isinstance(a, np.ndarray) or a.shape != shape or a.dtype != np.dtype(dtype):
        raise ValueError("Invalid array shape/dtype: " + label)


def _dimensions(s):
    if not isinstance(s, dict) or not isinstance(s.get("p"), dict):
        raise ValueError("Invalid state mapping")
    w, b, v, c = (s["p"].get(k) for k in KEYS)
    if not all(isinstance(a, np.ndarray) for a in (w, b, v, c)) or w.ndim != 2 or b.ndim != 1 or c.ndim != 1:
        raise ValueError("Invalid parameter dimensions")
    return w.shape[0], len(b), len(c)


def validate_state(s, d=None, c=6):
    """Check full p/m/v/coordinate-age state plus persistent identity metadata.

    No repair, clipping, conversion or reinitialization is performed. Metadata
    uses native int64 arrays, while all parameter/moment arrays are float64.
    """
    sd, h, sc = _dimensions(s)
    if h < 1 or sd < 1 or sc != c or (d is not None and sd != d):
        raise ValueError("State geometry mismatch")
    step = _integer(s.get("step"), "step")
    next_id = _integer(s.get("next_id"), "next_id")
    if step > np.iinfo(np.int64).max or next_id > np.iinfo(np.int64).max:
        raise ValueError("State integer overflow")
    shapes = {"w": (sd, h), "b": (h,), "v": (h, sc), "c": (sc,)}
    for group in GROUPS:
        if not isinstance(s.get(group), dict) or set(s[group]) != set(KEYS):
            raise ValueError("Invalid state group: " + group)
        for key in KEYS:
            a = s[group][key]
            _array(a, shapes[key], np.int64 if group == "age" else np.float64, group + "/" + key)
            if group == "age":
                _nonnegative(a, "coordinate age")
                if not np.less_equal(a, step).all():
                    raise ValueError("Coordinate age exceeds global step")
            else:
                _finite(a, group + "/" + key)
                if group == "v":
                    _nonnegative(a, "Adam second moment")
    for name in ("ids", "born"):
        _array(s.get(name), (h,), np.int64, name)
        _nonnegative(s[name], name)
    # Identity validation is metadata work; no sorting or renumbering occurs.
    if len(set(s["ids"].tolist())) != h or next_id <= int(s["ids"].max()):
        raise ValueError("Invalid persistent identity metadata")
    return s


def _state(s):
    d, _, c = _dimensions(s)
    return validate_state(s, d=d, c=c)


def _data(s, x, y):
    d, _, c = _dimensions(s)
    if not isinstance(x, np.ndarray) or x.ndim != 2 or x.dtype != np.float64 or x.shape[1] != d:
        raise ValueError("Input must be a float64 matrix with matching features")
    n = len(x)
    if n < 1:
        raise ValueError("Empty numerical input")
    _array(y, (n,), np.int64, "labels")
    _finite(x, "input matrix")
    _nonnegative(y, "labels")
    if not np.less(y, c).all():
        raise ValueError("Label outside class range")


def init(seed, h, d, c=6):
    seed, h, d, c = (_integer(v, n, 0 if n == "seed" else 1)
                     for v, n in ((seed, "seed"), (h, "width"), (d, "features"), (c, "classes")))
    rng = np.random.default_rng(np.random.SeedSequence([seed, 1, h]))
    p = {"w": rng.normal(0, 1 / np.sqrt(d), (d, h)), "b": np.zeros(h),
         "v": rng.normal(0, 1 / np.sqrt(h), (h, c)), "c": np.zeros(c)}
    s = {"p": p, "ids": np.arange(h, dtype=np.int64), "born": np.zeros(h, dtype=np.int64),
         "next_id": h, "step": 0}
    for group in ("m", "v", "age"):
        s[group] = {k: np.zeros_like(a, dtype=np.int64 if group == "age" else np.float64)
                    for k, a in p.items()}
    return validate_state(s, d=d, c=c)


def _retain_partial(exc, operation, state=None, arrays=None, **metadata):
    """Attach live references for the durable failure serializer, without scans.

    An incomplete state is intentionally not validated or repaired. Avoid
    serializing the same array twice within this record; the serializer owns
    actual copies/I/O. If this best-effort annotation itself fails (e.g. OOM),
    retain the original exception and durable unresolved call reservation.
    """
    try:
        seen, contained = set(), set()

        def visit(value):
            identity = id(value)
            if identity in seen:
                return
            seen.add(identity)
            if isinstance(value, np.ndarray):
                contained.add(identity)
            elif isinstance(value, dict):
                for child in value.values():
                    visit(child)
            elif isinstance(value, (tuple, list)):
                for child in value:
                    visit(child)

        visit(state)
        extra = {}
        for name, value in (arrays or {}).items():
            if isinstance(value, np.ndarray) and id(value) not in contained:
                extra[str(name)] = value
                contained.add(id(value))
        record = {"operation": operation, "state": state,
                  "available_partial_arrays": extra, **metadata}
        records = getattr(exc, "numerical_partial_states", None)
        if records is None:
            records = []
            exc.numerical_partial_states = records
        records.append(record)
    except BaseException:
        pass


def _copy_with_partial(s, operation):
    # copy.deepcopy normally creates this memo internally. Providing it here
    # preserves already returned partial arrays if a later allocation fails.
    memo = {}
    try:
        return copy.deepcopy(s, memo)
    except BaseException as exc:
        try:
            _retain_partial(exc, operation, memo.get(id(s)),
                            {str(key): value for key, value in memo.items()
                             if isinstance(value, np.ndarray)})
        except BaseException:
            pass
        raise


def clone(s):
    _state(s)
    # Copy contains no arithmetic; input validation carries through each exact
    # dtype-preserving copy. Avoid an unneeded second validation pass.
    return _copy_with_partial(s, "clone.deepcopy")


def grow(s, outgoing, event):
    _state(s)
    d, h, c = _dimensions(s)
    event = _integer(event, "event")
    if not isinstance(outgoing, np.ndarray) or outgoing.dtype != np.float64 or outgoing.ndim != 2 or outgoing.shape[1] != c or not len(outgoing):
        raise ValueError("Invalid outgoing growth block")
    k = len(outgoing)
    if s["next_id"] + k > np.iinfo(np.int64).max:
        raise ValueError("Unit identity overflow")
    _finite(outgoing, "outgoing growth block")
    t = _copy_with_partial(s, "grow.deepcopy")
    extra = expanded = None
    try:
        for group in GROUPS:
            for key, shape, axis in (("w", (d, k), 1), ("b", (k,), 0), ("v", outgoing.shape, 0)):
                extra = outgoing if group == "p" and key == "v" else np.zeros(shape, dtype=t[group][key].dtype)
                expanded = np.concatenate((t[group][key], extra), axis=axis)
                t[group][key] = expanded
                extra = expanded = None
        t["ids"] = np.r_[s["ids"], np.arange(s["next_id"], s["next_id"] + k)]
        t["born"] = np.r_[s["born"], np.full(k, event, dtype=np.int64)]
        t["next_id"] += k
        return validate_state(t, d=d, c=c)
    except BaseException as exc:
        try:
            _retain_partial(exc, "grow", t, {"pending_extra": extra, "pending_expanded": expanded})
        except BaseException:
            pass
        raise


def remove(s, indices):
    _state(s)
    d, h, c = _dimensions(s)
    raw = list(indices)
    idx = [_integer(i, "deleted index") for i in raw]
    if len(set(idx)) != len(idx) or any(i >= h for i in idx) or len(idx) >= h:
        raise ValueError("Invalid physical deletion indices")
    t = _copy_with_partial(s, "remove.deepcopy")
    keep = pending_slice = None
    try:
        keep = np.ones(h, dtype=bool)
        keep[idx] = False
        for group in GROUPS:
            pending_slice = t[group]["w"][:, keep]
            t[group]["w"] = pending_slice.copy()
            pending_slice = None
            pending_slice = t[group]["b"][keep]
            t[group]["b"] = pending_slice.copy()
            pending_slice = None
            pending_slice = t[group]["v"][keep, :]
            t[group]["v"] = pending_slice.copy()
            pending_slice = None
        t["ids"] = t["ids"][keep]
        t["born"] = t["born"][keep]
        return validate_state(t, d=d, c=c)
    except BaseException as exc:
        try:
            _retain_partial(exc, "remove", t, {"keep": keep, "pending_slice": pending_slice}, indices=idx)
        except BaseException:
            pass
        raise


def batches(seed, epoch, n, batch=128):
    for v, label, lower in ((seed, "seed", 0), (epoch, "epoch", 0), (n, "rows", 1), (batch, "batch", 1)):
        _integer(v, label, lower)
    ids = np.random.default_rng(np.random.SeedSequence([seed, 2, epoch])).permutation(n)
    return [ids[i:i + batch] for i in range(0, n, batch)]


def _hidden_logits(s, x):
    p = s["p"]
    z = _finite(x @ p["w"] + p["b"], "preactivation")
    hidden = _finite(np.tanh(z), "hidden")
    logits = _finite(hidden @ p["v"] + p["c"], "logits")
    return logits, hidden


def _forward(s, x):
    logits, hidden = _hidden_logits(s, x)
    # The max is a selection from an already finite array. It cannot introduce
    # nonfinite values; subtraction can, so its result is explicitly checked.
    shifted = _finite(logits - logits.max(axis=1, keepdims=True), "softmax shift")
    e = _finite(np.exp(shifted), "softmax exponential")
    den = _finite(e.sum(axis=1, keepdims=True), "softmax denominator")
    _positive(den, "softmax denominator")
    prob = _finite(e / den, "probabilities")
    return logits, hidden, prob


def _stable_ce(logits, y):
    # Preserve old loss arithmetic even though the forward has probabilities;
    # -log(prob[y]) is not substituted for the stable-logit CE expression.
    z = _finite(logits - logits.max(axis=1, keepdims=True), "CE shift")
    e = _finite(np.exp(z), "CE exponential")
    den = _finite(e.sum(axis=1), "CE denominator")
    _positive(den, "CE denominator")
    log_den = _finite(np.log(den), "CE log denominator")
    return _finite(log_den - z[np.arange(len(y)), y], "CE losses")


def gate(s, x, y):
    _state(s)
    _data(s, x, y)
    logits, _, _ = _forward(s, x)
    vec = _stable_ce(logits, y)
    ce = float(vec.mean())
    _finite(ce, "mean CE")
    return {"losses": vec, "ce": ce}


def shared_metrics(s, x, y):
    _state(s)
    _data(s, x, y)
    logits, _, _ = _forward(s, x)
    vec = _stable_ce(logits, y)
    ce = float(vec.mean())
    correct = logits.argmax(1) == y
    accuracy = float(correct.mean())
    _finite(ce, "mean CE")
    _finite(accuracy, "accuracy")
    return {"losses": vec, "ce": ce, "accuracy": accuracy, "correct": correct}


def _gradients(s, x, y):
    _, hidden, pr = _forward(s, x)
    pr[np.arange(len(y)), y] -= 1
    _finite(pr, "gradient residual")
    pr /= len(y)
    _finite(pr, "normalized gradient residual")
    back = _finite(pr @ s["p"]["v"].T, "hidden backpropagation")
    square = _finite(hidden * hidden, "hidden square")
    derivative = _finite(1 - square, "tanh derivative")
    dh = _finite(back * derivative, "hidden gradient")
    g = {"w": x.T @ dh, "b": dh.sum(0), "v": hidden.T @ pr, "c": pr.sum(0)}
    for k in KEYS:
        _finite(g[k], "gradient/" + k)
    return g


def _adam(s, g, lr, clip):
    # Keep the source's ordered sum of four separately reduced squared blocks.
    sums = []
    for k in KEYS:
        squares = _finite(g[k] * g[k], "squared gradient/" + k)
        sums.append(_finite(np.sum(squares), "gradient norm block/" + k))
    total = _finite(sum(sums), "gradient squared norm")
    norm = _finite(np.sqrt(total), "gradient norm")
    mult = min(1., clip / max(float(norm), 1e-300))
    _finite(mult, "global clipping multiplier")
    for k in KEYS:
        a = _finite(g[k] * mult, "clipped gradient/" + k)
        s["m"][k] *= .9
        _finite(s["m"][k], "decayed first moment/" + k)
        delta_m = _finite(.1 * a, "first moment increment/" + k)
        s["m"][k] += delta_m
        _finite(s["m"][k], "first moment/" + k)
        s["v"][k] *= .999
        _finite(s["v"][k], "decayed second moment/" + k)
        weighted = _finite(.001 * a, "weighted clipped gradient/" + k)
        delta_v = _finite(weighted * a, "second moment increment/" + k)
        s["v"][k] += delta_v
        _finite(s["v"][k], "second moment/" + k)
        s["age"][k] += 1
        age = s["age"][k]
        mpow = _finite(.9 ** age, "first moment power/" + k)
        mden = _finite(1 - mpow, "first moment denominator/" + k)
        _positive(mden, "first moment denominator/" + k)
        vpow = _finite(.999 ** age, "second moment power/" + k)
        vden = _finite(1 - vpow, "second moment denominator/" + k)
        _positive(vden, "second moment denominator/" + k)
        mhat = _finite(s["m"][k] / mden, "corrected first moment/" + k)
        vhat = _finite(s["v"][k] / vden, "corrected second moment/" + k)
        sqrt_v = _finite(np.sqrt(vhat), "Adam root/" + k)
        denominator = _finite(sqrt_v + 1e-8, "Adam denominator/" + k)
        _positive(denominator, "Adam denominator/" + k)
        numerator = _finite(lr * mhat, "Adam numerator/" + k)
        update = _finite(numerator / denominator, "Adam update/" + k)
        s["p"][k] -= update
        _finite(s["p"][k], "updated parameter/" + k)
    s["step"] += 1
    _state(s)
    return int(mult < 1)


def train_epoch(s, x, y, batches, lr=.003, clip=5., progress=None, observer=None):
    """Mutate s; return (successful batch count, clipped batch count).

    progress(batch_size) runs only AFTER the complete successful update/state
    check. On failure s remains the actual partial state for durable capture.
    There is no internal catch, rollback, retry, cap or stopping shortcut.
    """
    _state(s)
    _data(s, x, y)
    _finite(lr, "learning rate")
    _finite(clip, "clip")
    _positive(lr, "learning rate")
    _positive(clip, "clip")
    updates = clipped = 0
    for ids in batches:
        if not isinstance(ids, np.ndarray) or ids.ndim != 1 or ids.dtype != np.int64 or len(ids) == 0:
            raise ValueError("Invalid minibatch indices")
        _nonnegative(ids, "minibatch index")
        if not np.less(ids, len(y)).all():
            raise ValueError("Minibatch index outside input")
        if s["step"] >= np.iinfo(np.int64).max:
            raise ValueError("Adam step would overflow")
        clipped += _adam(s, _gradients(s, x[ids], y[ids]), lr, clip)
        updates += 1
        if progress is not None:
            progress(len(ids))
        if observer is not None:
            observer(s, ids, clipped)
    return updates, clipped


def proposal(s, x, y, k, event, seed):
    _state(s)
    _data(s, x, y)
    d, h, c = _dimensions(s)
    k, event, seed = _integer(k, "growth amount", 1), _integer(event, "event"), _integer(seed, "seed")
    if k > min(c, d):
        raise ValueError("Growth request exceeds SVD dimensions")
    _, _, r = _forward(s, x)
    r[np.arange(len(y)), y] -= 1
    _finite(r, "proposal residual")
    product = _finite(r.T @ x, "proposal matrix product")
    g = _finite(product / len(y), "proposal matrix")
    u, sv, vh = np.linalg.svd(g, full_matrices=False)
    _finite(u, "proposal left singular vectors")
    _finite(sv, "proposal singular values")
    _finite(vh, "proposal right singular vectors")
    # Keep the inherited random draw and QR even though GradMax uses u.
    draw = _finite(np.random.default_rng(np.random.SeedSequence([seed, 3, event])).normal(size=(c, k)), "proposal QR draw")
    q, qr_r = np.linalg.qr(draw)
    _finite(q, "proposal QR Q")
    _finite(qr_r, "proposal QR R")
    row_norms = _finite(np.linalg.norm(s["p"]["v"], axis=1), "proposal outgoing row norms")
    mean_norm = _finite(row_norms.mean(), "proposal mean norm")
    scale = float(np.clip(mean_norm, .05, 2.))
    _finite(scale, "proposal scale")
    out = _finite(u[:, :k].T * scale, "proposal outgoing directions")
    # E13 observes actual operands and returned factors in this same reserved call.
    # These are the locals actually consumed/returned above; no factor or RNG replay.
    observed = dict(residual=r, product=product, svd_input=g, svd_u=u,
                    singular_values=sv, svd_vh=vh, qr_input=draw, qr_q=q,
                    qr_r=qr_r, row_norms=row_norms, mean_norm=float(mean_norm))
    return out, {"singular_values": sv.tolist(), "scale": scale,
                 "matrix_sha256": hashlib.sha256(np.ascontiguousarray(g).tobytes()).hexdigest(),
                 "randomized": False, "qr_executed": True, "event": event,
                 "observed_factors": observed}


def norms(s):
    _state(s)
    # Validate the multiplication as well as every resulting row, even if a
    # later metadata filter would make the row ineligible.
    squared = _finite(s["p"]["v"] * s["p"]["v"], "outgoing squared entries")
    result = _finite(squared.sum(axis=1), "outgoing squared norms")
    _nonnegative(result, "outgoing squared norms")
    return result


def _selection_row(row, n=None):
    if not isinstance(row, dict) or row.get("kind") not in ("continue", "grow", "delete"):
        raise ValueError("Invalid candidate row")
    width = _integer(row.get("width"), "candidate width", 1)
    _integer(row.get("order"), "candidate order")
    _state(row["state"])
    if len(row["state"]["p"]["b"]) != width:
        raise ValueError("Candidate width disagrees with state")
    losses = row.get("losses")
    if not isinstance(losses, np.ndarray) or losses.ndim != 1 or losses.dtype != np.float64 or len(losses) < 2 or (n is not None and len(losses) != n):
        raise ValueError("Candidate losses must be aligned float64 vectors with at least two rows")
    _finite(losses, "candidate loss vector")
    _finite(row["ce"], "candidate supplied CE")
    return losses


def _paired(base, losses):
    gain = _finite(base - losses, "paired gain vector")
    mean = float(gain.mean())
    # Do not reuse mean inside std or reconstruct gain from separate means.
    se = float(gain.std(ddof=1) / np.sqrt(len(gain)))
    _finite(mean, "paired mean")
    _finite(se, "paired standard error")
    _nonnegative(se, "paired standard error")
    return mean, se


def select_pair(continuation_row, challenger_row):
    base = _selection_row(continuation_row)
    losses = _selection_row(challenger_row, len(base))
    if continuation_row["kind"] != "continue" or continuation_row["order"] != 0 or challenger_row["kind"] not in ("grow", "delete") or challenger_row["order"] != 1:
        raise ValueError("Single challenger requires fixed continuation/challenger orders 0/1")
    mean, se = _paired(base, losses)
    ok = mean > .002 + .5 * se if challenger_row["kind"] == "grow" else -mean <= .002
    # CE values are the means already charged and returned by the gate calls.
    # This single-pair interface does not repeat independent means or calculate
    # a continuation self-difference/std. The screened interface below does.
    for row in (continuation_row, challenger_row):
        row["score"] = float(row["ce"]) + .001 * row["width"]
        _finite(row["score"], "candidate penalized score")
    continuation_row.update(mean_gain=0., empirical_se=0., eligible=True)
    challenger_row.update(mean_gain=mean, empirical_se=se, eligible=bool(ok))
    if ok and (challenger_row["score"], challenger_row["width"], 1) < (continuation_row["score"], continuation_row["width"], 0):
        return challenger_row
    return continuation_row


def select_screened(rows):
    if not rows or rows[0].get("kind") != "continue" or rows[0].get("order") != 0:
        raise ValueError("Screened selection requires leading continuation")
    base = rows[0]["losses"]
    eligible = []
    for row in rows:
        losses = _selection_row(row, len(base))
        mean, se = _paired(base, losses)
        kind = row["kind"]
        ok = kind == "continue"
        if kind == "grow":
            ok = mean > .002 + .5 * se
        if kind == "delete":
            ok = -mean <= .002
        ce = float(losses.mean())  # Deliberately retain the original extra mean.
        _finite(ce, "screened recomputed CE")
        score = ce + .001 * row["width"]
        _finite(score, "screened penalized score")
        row.update(mean_gain=mean, empirical_se=se, eligible=bool(ok), score=score)
        if ok:
            eligible.append(row)
    return min(eligible, key=lambda row: (row["score"], row["width"], row["order"]))


def _rank_original(s, x, y, eligible, observer=None):
    # Full fallback recomputes the baseline and physically deletes each unit.
    # These are public checked calls: nested entry scans/copies are real work.
    t = base = loss = delta = None
    t_index = None
    try:
        base = gate(s, x, y)["losses"]
        if observer is not None:
            observer("fallback_start", {"base": base})
        scores = []
        for j in eligible:
            t = remove(s, [int(j)])
            t_index = int(j)
            loss = gate(t, x, y)["losses"]
            delta = _finite(loss - base, "fallback ablation differences")
            score = float(delta.mean())
            _finite(score, "fallback ablation score")
            scores.append((score, int(j), int(s["ids"][j])))
            if observer is not None:
                observer("fallback_unit", {"state": t, "physical_index": int(j),
                    "stable_id": int(s["ids"][j]), "losses": loss, "score": score})
        return sorted(scores), base
    except BaseException as exc:
        try:
            _retain_partial(exc, "rank_cached.physical_deletion_fallback", t,
                            {"base": base, "last_available_loss": loss, "last_available_delta": delta},
                            physical_index=t_index)
        except BaseException:
            pass
        raise


def rank_cached(s, x, y, event, cfg, observer=None):
    _state(s)
    _data(s, x, y)
    event = _integer(event, "event")
    probation = _integer(cfg.get("probation", 2), "probation")
    d, h, c = _dimensions(s)
    # Valid states and x are float64; the old dtype fallback is unreachable.
    eligible = np.flatnonzero(event - s["born"] >= probation)
    e, n = len(eligible), len(y)
    logits, hidden = _hidden_logits(s, x)
    base = _stable_ce(logits, y)
    if observer is not None:
        observer("cached_start", {"eligible": eligible, "hidden": hidden,
            "logits": logits, "base": base, "event": event, "probation": probation})
    scores = []
    for j in eligible:
        contribution = _finite(hidden[:, j, None] * s["p"]["v"][j, None, :], "cached unit contribution")
        deleted = _finite(logits - contribution, "cached deleted logits")
        loss = _stable_ce(deleted, y)
        delta = _finite(loss - base, "cached ablation differences")
        score = float(delta.mean())
        _finite(score, "cached ablation score")
        scores.append((score, int(j), int(s["ids"][j])))
        if observer is not None:
            observer("cached_unit", {"physical_index": int(j), "stable_id": int(s["ids"][j]),
                "losses": loss, "score": score})
    scores.sort()  # Preserve source score/index/ID ordering, not norm-rule ties.
    abs_hidden = _finite(np.abs(hidden), "absolute hidden")
    abs_outgoing = _finite(np.abs(s["p"]["v"]), "absolute outgoing")
    absolute_bound = _finite(abs_hidden @ abs_outgoing, "cancellation bound")
    abs_logits = _finite(np.abs(logits), "absolute logits")
    scale = max(1., float(np.max(abs_logits)), float(np.max(absolute_bound)))
    _finite(scale, "ranking scale")
    tolerance = max(1e-12, 128 * np.finfo(np.float64).eps * (d + h + c + 1) * scale)
    _finite(tolerance, "ranking tolerance")
    gaps = _finite(np.diff([r[0] for r in scores]), "adjacent ranking gaps")
    ambiguous = bool(np.any(gaps <= 2 * tolerance))
    metadata = {"event": event, "width": h, "eligible": e, "path": "cached",
                "fallback": False, "tolerance": tolerance,
                "minimum_adjacent_gap": float(gaps.min()) if len(gaps) else None,
                "unit_chunk_size": 1}
    if observer is not None:
        observer("cached_finish", {"scores": scores, "absolute_bound": absolute_bound,
            "scale": scale, "tolerance": tolerance, "gaps": gaps,
            "ambiguous": ambiguous, "metadata": metadata})
    if ambiguous:
        scores, base = _rank_original(s, x, y, eligible, observer=observer)
        metadata.update(path="tie_fallback", fallback=True)
    if observer is not None:
        observer("rank_finish", {"scores": scores, "base": base, "metadata": metadata})
    return scores, base, metadata
