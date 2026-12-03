"""Small one-thread algebra checks for R04-C1--C3. No training datasets.

The finite-state theorem is about real arithmetic. These checks use float64
and explicitly initialized optimizer states, including arbitrary nonzero moments;
they do not assert these arbitrary states came from network training.
"""
from __future__ import annotations

import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_name] = "1"

import copy
import hashlib
import json
from pathlib import Path
import platform
import time

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KEYS = ("w", "b", "v", "c")


def check_control():
    base = ROOT / "research/continuous_20261012"
    if (base / "STOP.json").exists():
        raise RuntimeError("STOP.json present: no compute permitted")
    control = json.loads((base / "CONTROL.json").read_text())
    if control["mode"] != "active" or control["round"] != "round04":
        raise RuntimeError("Round 4 active control required")
    return control


def forward(s, x):
    p = s["p"]
    h = np.tanh(x @ p["w"] + p["b"])
    z = h @ p["v"] + p["c"]
    ez = np.exp(z - z.max(axis=1, keepdims=True))
    prob = ez / ez.sum(axis=1, keepdims=True)
    return z, h, prob


def gradients(s, x, y):
    _, h, delta = forward(s, x)
    delta[np.arange(len(y)), y] -= 1.0
    delta /= len(y)
    dh = (delta @ s["p"]["v"].T) * (1 - h * h)
    return {"w": x.T @ dh, "b": dh.sum(axis=0),
            "v": h.T @ delta, "c": delta.sum(axis=0)}


def ce(s, x, y):
    z = forward(s, x)[0]
    z = z - z.max(axis=1, keepdims=True)
    return np.log(np.exp(z).sum(axis=1)) - z[np.arange(len(y)), y]


def embed(s, r):
    idx = np.repeat(np.arange(len(r)), r)
    rr = r[idx].astype(float)
    out = {}
    for group in ("p", "m", "v", "age"):
        a = s[group]
        out[group] = {"w": a["w"][:, idx].copy(),
                      "b": a["b"][idx].copy(),
                      "v": a["v"][idx, :].copy(),
                      "c": a["c"].copy()}
        if group == "p":
            out[group]["v"] /= rr[:, None]
        elif group in ("m", "v"):
            power = 1 if group == "m" else 2
            out[group]["w"] /= rr[None, :] ** power
            out[group]["b"] /= rr ** power
    return out


def expected_gradient(g, r):
    idx = np.repeat(np.arange(len(r)), r)
    rr = r[idx].astype(float)
    return {"w": g["w"][:, idx] / rr[None, :],
            "b": g["b"][idx] / rr,
            "v": g["v"][idx, :], "c": g["c"].copy()}


def update(s, g, lr, clip, eps, r=None, mode="correct"):
    weights = {k: 1.0 for k in KEYS}
    eps_scale = {k: 1.0 for k in KEYS}
    lr_scale = {k: 1.0 for k in KEYS}
    if r is not None and mode != "ordinary":
        rr = np.repeat(np.asarray(r, float), r)
        if mode != "wrong_clip":
            weights.update(w=rr[None, :], b=rr, v=1 / rr[:, None])
        if mode != "wrong_epsilon":
            eps_scale.update(w=1 / rr[None, :], b=1 / rr)
        if mode != "wrong_outgoing_rate":
            lr_scale["v"] = 1 / rr[:, None]
    norm = np.sqrt(sum(np.sum(weights[k] * g[k] ** 2) for k in KEYS))
    mult = min(1.0, clip / max(float(norm), 1e-300))
    for k in KEYS:
        q = g[k] * mult
        s["m"][k] = .9 * s["m"][k] + .1 * q
        s["v"][k] = .999 * s["v"][k] + .001 * q * q
        s["age"][k] += 1
        mhat = s["m"][k] / (1 - .9 ** s["age"][k])
        vhat = s["v"][k] / (1 - .999 ** s["age"][k])
        s["p"][k] -= lr * lr_scale[k] * mhat / (np.sqrt(vhat) + eps * eps_scale[k])
    return float(norm), mult


def state_error(a, b):
    return {group: max(float(np.max(np.abs(a[group][k] - b[group][k])))
                       for k in KEYS) for group in ("p", "m", "v", "age")}


def init(rng, force_active=False):
    d, h, classes = 4, 4, 3
    p = {"w": rng.normal(0, .2, (d, h)), "b": rng.normal(0, .1, h),
         "v": rng.normal(0, .8, (h, classes)), "c": rng.normal(0, .1, classes)}
    if force_active:
        p["w"] *= 0
        p["b"] *= 0
        p["v"] *= 20
    return {"p": p,
            "m": {k: rng.normal(0, .03, a.shape) for k, a in p.items()},
            "v": {k: rng.uniform(.02, .2, a.shape) for k, a in p.items()},
            "age": {k: rng.integers(1, 150, a.shape) for k, a in p.items()}}


def finite_case(seed, eps, clip, force_active=False, steps=80):
    rng = np.random.default_rng(seed)
    r = np.array([1, 2, 3, 4])
    s = init(rng, force_active)
    duplicate = embed(s, r)
    probes = rng.normal(size=(11, 4))
    labels = rng.integers(0, 3, len(probes))
    maxima = {"p": 0., "m": 0., "v": 0., "age": 0., "gradient": 0.,
              "logit": 0., "ce": 0., "clip_multiplier": 0., "gradient_norm": 0.}
    scaled = {"gradient": 0., "gradient_norm": 0., "p": 0., "logit": 0.}
    active = 0
    for t in range(steps):
        x = rng.normal(size=(7 + t % 5, 4)) * (50 if force_active else 1)
        y = rng.integers(0, 3, len(x))
        lr = .003 * (1 + .25 * np.sin(t / 7))
        g = gradients(s, x, y)
        gp = gradients(duplicate, x, y)
        ge = expected_gradient(g, r)
        maxima["gradient"] = max(maxima["gradient"],
                                    max(float(np.max(np.abs(gp[k] - ge[k]))) for k in KEYS))
        scaled["gradient"] = max(scaled["gradient"],
            max(float(np.max(np.abs(gp[k] - ge[k]))) /
                (1 + float(np.max(np.abs(ge[k])))) for k in KEYS))
        norm, mult = update(s, g, lr, clip, eps)
        normp, multp = update(duplicate, gp, lr, clip, eps, r)
        active += mult < 1
        expected = embed(s, r)
        for group, value in state_error(duplicate, expected).items():
            maxima[group] = max(maxima[group], value)
        scaled["p"] = max(scaled["p"],
            max(float(np.max(np.abs(duplicate["p"][k] - expected["p"][k]))) /
                (1 + float(np.max(np.abs(expected["p"][k])))) for k in KEYS))
        maxima["gradient_norm"] = max(maxima["gradient_norm"], abs(normp - norm))
        scaled["gradient_norm"] = max(scaled["gradient_norm"], abs(normp - norm) / (1 + norm))
        maxima["clip_multiplier"] = max(maxima["clip_multiplier"], abs(multp - mult))
        maxima["logit"] = max(maxima["logit"], float(np.max(np.abs(
            forward(s, probes)[0] - forward(duplicate, probes)[0]))))
        scaled["logit"] = max(scaled["logit"], float(np.max(np.abs(
            forward(s, probes)[0] - forward(duplicate, probes)[0]))) /
            (1 + float(np.max(np.abs(forward(s, probes)[0])))))
        maxima["ce"] = max(maxima["ce"], float(np.max(np.abs(
            ce(s, probes, labels) - ce(duplicate, probes, labels)))))
    assert max(value for key, value in maxima.items()
               if key not in ("gradient", "gradient_norm")) < 1e-9, maxima
    assert max(scaled.values()) < 1e-9, scaled
    assert maxima["age"] == 0
    if force_active or clip < .1:
        assert active > 0
    return {"seed": seed, "steps": steps, "replication": r.tolist(),
            "epsilon": eps, "clip_threshold": clip, "force_active": force_active,
            "clipped_original_steps": int(active), "max_absolute_errors": maxima,
            "max_scaled_errors_denominator_one_plus_reference_max": scaled}


def counterexample():
    a, lr, r = .1, .003, np.array([2])
    p = {"w": np.array([[1.]]), "b": np.zeros(1),
         "v": np.array([[a, -a]]), "c": np.zeros(2)}
    s = {"p": p}
    for group in ("m", "v", "age"):
        s[group] = {k: np.zeros_like(value, dtype=np.int64 if group == "age" else float)
                    for k, value in p.items()}
    duplicate = embed(s, r)
    x, y = np.ones((1, 1)), np.zeros(1, dtype=int)
    before = float(np.max(np.abs(forward(s, x)[0] - forward(duplicate, x)[0])))
    gs, gd = gradients(s, x, y), gradients(duplicate, x, y)
    assert all(np.all(gs[k] != 0) and np.all(gd[k] != 0) for k in KEYS)
    norm, mult = update(s, gs, lr, 5., 0.)
    normd, multd = update(duplicate, gd, lr, 5., 0., r, "ordinary")
    actual = float(forward(duplicate, x)[0][0, 0] - forward(s, x)[0][0, 0])
    expected = lr * np.tanh(1 + 2 * lr)
    assert before == 0 and mult == multd == 1
    assert abs(actual - expected) < 1e-14 and actual > 0
    return {"initial_max_logit_difference": before, "epsilon": 0.,
            "original_gradient_norm": norm, "ordinary_duplicate_gradient_norm": normd,
            "clip_threshold": 5., "original_clip_multiplier": mult,
            "duplicate_clip_multiplier": multd, "class0_logit_gap": actual,
            "analytic_class0_logit_gap": float(expected),
            "analytic_formula_absolute_error": abs(actual - expected),
            "original_ce": float(ce(s, x, y)[0]),
            "ordinary_duplicate_ce": float(ce(duplicate, x, y)[0])}


def ablations():
    rng = np.random.default_rng(74102)
    r = np.array([1, 2, 3, 4])
    base = init(rng)
    x, y = rng.normal(size=(13, 4)), rng.integers(0, 3, 13)
    out = {}
    for mode in ("correct", "wrong_epsilon", "wrong_clip", "wrong_outgoing_rate", "ordinary"):
        s, duplicate = copy.deepcopy(base), embed(base, r)
        norm, mult = update(s, gradients(s, x, y), .003, .01, .05)
        normd, multd = update(duplicate, gradients(duplicate, x, y), .003, .01, .05, r, mode)
        error = state_error(duplicate, embed(s, r))
        logit_gap = float(np.max(np.abs(forward(duplicate, x)[0] - forward(s, x)[0])))
        out[mode] = {"max_absolute_state_errors": error, "max_absolute_logit_gap": logit_gap,
                     "original_clip_multiplier": mult, "duplicate_clip_multiplier": multd,
                     "original_gradient_norm": norm, "duplicate_clipping_norm": normd}
        if mode == "correct":
            assert logit_gap < 1e-12 and error["p"] < 1e-12
        else:
            assert logit_gap > 1e-7, (mode, logit_gap)
    return out


def main():
    control = check_control()
    started = time.perf_counter()
    cases = []
    for seed in (17, 43, 98):
        for eps in (1e-8, .05):
            for clip, force in ((5., False), (.05, False), (5., True)):
                check_control()
                cases.append(finite_case(seed, eps, clip, force))
    result = {
        "status": "all_checks_passed", "scope": "synthetic_float64_algebra_checks_not_performance_evidence",
        "control_round": control["round"], "control_updated_at_utc": control["updated_at_utc"],
        "python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform(),
        "thread_limits": {name: os.environ[name] for name in
                          ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")},
        "finite_step_cases": cases, "total_finite_steps_checked": sum(c["steps"] for c in cases),
        "ordinary_adam_analytic_counterexample": counterexample(),
        "single_step_ablations": ablations(),
        "runtime_seconds": time.perf_counter() - started,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "proof_sha256": hashlib.sha256((HERE / "OPTIMIZER_CONJUGACY_PROOF.md").read_bytes()).hexdigest(),
    }
    path = HERE / "conjugacy_results.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "cases": len(cases),
                      "steps": result["total_finite_steps_checked"],
                      "max_state_error": max(c["max_absolute_errors"]["p"] for c in cases),
                      "max_logit_error": max(c["max_absolute_errors"]["logit"] for c in cases),
                      "runtime_seconds": result["runtime_seconds"], "results": str(path)}, indent=2))


if __name__ == "__main__":
    main()
