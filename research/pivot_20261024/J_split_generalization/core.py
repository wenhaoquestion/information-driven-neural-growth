"""J1 tanh/SGD primitives and deterministic geometry checks.

Loss derivatives use HALF MSE. Inputs already include the final bias column.
This module never runs checks or experiments on import.
"""
from __future__ import annotations

import hashlib
import os

for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_key] = "1"

import numpy as np


def predict(p, x):
    hidden = np.tanh(x @ p["theta"].T)
    return hidden @ p["a"] + p["c"]


def gradient(p, x, y):
    """All-coordinate derivatives of mean((f-y)**2)/2."""
    hidden = np.tanh(x @ p["theta"].T)
    residual = (hidden @ p["a"] + p["c"] - y) / len(y)
    hidden_gradient = residual[:, None] * p["a"][None, :] * (1-hidden**2)
    return {
        "theta": hidden_gradient.T @ x,
        "a": hidden.T @ residual,
        "c": np.array(residual.sum(), dtype=np.float64),
    }


def clone(p):
    return {key: value.copy() for key, value in p.items()}


def init(rng, h, d=6):
    """Protocol normal distributions specify variance, not standard deviation."""
    if h <= 0 or d <= 0:
        raise ValueError("h and d must be positive")
    theta = np.zeros((h, d+1), dtype=np.float64)
    theta[:, :d] = rng.normal(0.0, 1/np.sqrt(d), size=(h, d))
    return {
        "theta": theta,
        "a": rng.normal(0.0, np.sqrt(.04/h), size=h),
        "c": np.array(0.0, dtype=np.float64),
    }


def sgd(p, x, y, lr):
    """One simultaneous vanilla SGD update, in place; no optimizer state."""
    grads = gradient(p, x, y)
    for key in ("theta", "a", "c"):
        p[key] -= lr * grads[key]


def splitting_matrices(p, x, y):
    """Return S_j=mean[(f-y)*a_j*tanh''(z_j)*xbar*xbar.T]."""
    hidden = np.tanh(x @ p["theta"].T)
    residual = hidden @ p["a"] + p["c"] - y
    second = -2*hidden*(1-hidden**2)
    coefficients = residual[:, None] * p["a"][None, :] * second
    matrices = np.einsum("nh,ni,nj->hij", coefficients, x, x, optimize=True) / len(y)
    # Only remove floating-point antisymmetry; this is not a PSD projection.
    return .5 * (matrices + matrices.transpose(0, 2, 1))


def split(p, j, v, eps):
    """Replace j by its + child and append its - child, with signed a_j/2."""
    v = np.asarray(v, dtype=np.float64)
    if not 0 <= j < len(p["a"]):
        raise IndexError("split node outside parent width")
    if v.shape != p["theta"][j].shape:
        raise ValueError("split direction has the wrong shape")
    original = p["theta"][j]
    theta = np.concatenate((p["theta"].copy(), (original-eps*v)[None, :]), axis=0)
    theta[j] = original+eps*v
    outgoing = np.concatenate((p["a"].copy(), np.array([p["a"][j]/2])))
    outgoing[j] = p["a"][j]/2
    return {"theta": theta, "a": outgoing, "c": p["c"].copy()}


def birth(p, rng):
    """A random incoming feature with zero bias and zero outgoing coefficient."""
    d = p["theta"].shape[1]-1
    new_theta = np.zeros(d+1, dtype=np.float64)
    new_theta[:d] = rng.normal(0.0, 1/np.sqrt(d), size=d)
    return {
        "theta": np.concatenate((p["theta"].copy(), new_theta[None, :]), axis=0),
        "a": np.concatenate((p["a"].copy(), np.array([0.0]))),
        "c": p["c"].copy(),
    }


def check_geometry():
    """Finite, non-training smoke checks; the caller owns the lock and budget.

    Returns JSON-compatible evidence or raises AssertionError. Mathematical
    fixtures and tolerances are independent of scientific data and results.
    """
    namespace = "P09-J1-SSD-GENERALIZATION/math-checks/v1"
    number = int.from_bytes(hashlib.sha256(namespace.encode()).digest()[:16], "little")
    rng = np.random.default_rng(number)
    x = np.column_stack((rng.normal(size=(17, 6)), np.ones(17)))
    p = init(rng, 3)
    p["theta"][:, -1] = np.array([.3, -.2, .1])
    p["a"][:] = np.array([.7, -.9, .4])
    p["c"][...] = .17
    y = rng.normal(size=17)

    def half_mse(params, inputs, labels):
        return float(.5*np.mean((predict(params, inputs)-labels)**2))

    analytic = gradient(p, x, y)
    finite_difference_errors = []
    delta = 1e-6
    for key in ("theta", "a", "c"):
        for index in np.ndindex(p[key].shape):
            positive, negative = clone(p), clone(p)
            positive[key][index] += delta
            negative[key][index] -= delta
            numerical = (half_mse(positive, x, y)-half_mse(negative, x, y))/(2*delta)
            finite_difference_errors.append(abs(float(numerical-analytic[key][index])))
    gradient_error = max(finite_difference_errors)
    assert gradient_error < 2e-7, ("half-MSE gradient", gradient_error)

    matrices = splitting_matrices(p, x, y)
    symmetry_error = float(np.max(np.abs(matrices-matrices.transpose(0, 2, 1))))
    assert symmetry_error < 1e-13, ("S symmetry", symmetry_error)
    eigen_errors = []
    for matrix in matrices:
        eigenvalues, vectors = np.linalg.eigh(matrix)
        eigen_errors.append(float(np.max(np.abs(matrix @ vectors-vectors*eigenvalues))))
    assert max(eigen_errors) < 1e-10, ("S eigendecomposition", eigen_errors)

    direction = rng.normal(size=7)
    direction /= np.linalg.norm(direction)
    unchanged = clone(p)
    zero = split(p, 1, direction, 0.0)
    zero_error = float(np.max(np.abs(predict(zero, x)-predict(p, x))))
    assert zero_error < 2e-12, ("zero split function", zero_error)
    assert all(np.array_equal(p[key], unchanged[key]) for key in p), "split mutated parent"
    assert zero["a"][1] == p["a"][1]/2 and zero["a"][-1] == p["a"][1]/2

    born = birth(p, rng)
    birth_error = float(np.max(np.abs(predict(born, x)-predict(p, x))))
    assert birth_error < 2e-12, ("zero outgoing birth function", birth_error)
    assert born["theta"][-1, -1] == 0 and born["a"][-1] == 0
    birth_hidden_gradient = float(np.max(np.abs(gradient(born, x, y)["theta"][-1])))
    assert birth_hidden_gradient == 0.0, "zero outgoing birth hidden gradient"

    gauge = clone(p)
    gauge["theta"][1] *= -1
    gauge["a"][1] *= -1
    gauge_prediction_error = float(np.max(np.abs(predict(gauge, x)-predict(p, x))))
    gauge_matrices = splitting_matrices(gauge, x, y)
    gauge_matrix_error = float(np.max(np.abs(gauge_matrices-matrices)))
    gauge_spectrum_error = float(np.max(np.abs(np.linalg.eigvalsh(gauge_matrices)
                                                - np.linalg.eigvalsh(matrices))))
    gauge_split_error = float(np.max(np.abs(predict(split(gauge, 1, direction, .08), x)
                                            - predict(split(p, 1, direction, .08), x))))
    assert max(gauge_prediction_error, gauge_matrix_error,
               gauge_spectrum_error, gauge_split_error) < 2e-12, "signed tanh gauge"

    # A manufactured nondegenerate Taylor fixture: z=.7 and v.T*x=1.
    # Labels set residual r=-q, hence v.T*S*v=-mean(q**2)<0 for both signs of a.
    xt = x.copy()
    xt[:, 0] = 1.0
    vt = np.zeros(7)
    vt[0] = 1.0
    taylor = []
    for amplitude in (.8, -.8):
        pt = {"theta": np.zeros((1, 7)), "a": np.array([amplitude]), "c": np.array(.1)}
        pt["theta"][0, -1] = .7
        activation = np.tanh(.7)
        q = amplitude*(-2*activation*(1-activation**2))
        labels = predict(pt, xt)+q
        matrix = splitting_matrices(pt, xt, labels)[0]
        curvature = float(vt @ matrix @ vt)
        assert abs(curvature+q*q) < 1e-12 and curvature < 0, "manufactured curvature"
        origin_loss = half_mse(pt, xt, labels)
        errors, details = [], []
        for epsilon in (.08, .04, .02):
            actual = half_mse(split(pt, 0, vt, epsilon), xt, labels)-origin_loss
            predicted = .5*epsilon**2*curvature
            error = abs(actual-predicted)
            errors.append(error)
            details.append({"epsilon": epsilon, "half_mse_change": actual,
                            "predicted_half_mse_change": predicted,
                            "absolute_remainder": error,
                            "normalized_coefficient_error": abs(2*actual/epsilon**2-curvature)})
            assert actual < 0, ("manufactured small-step descent", amplitude, epsilon)
        ratios = [errors[i]/errors[i+1] for i in range(2)]
        assert all(12 < ratio < 20 for ratio in ratios), ("fourth-order Taylor remainder", ratios)
        assert details[-1]["normalized_coefficient_error"] < .002*abs(curvature), "Taylor coefficient"
        assert np.array_equal(splitting_matrices(pt, xt, predict(pt, xt)),
                              np.zeros((1, 7, 7))), "noiseless true-parent S must be zero"
        taylor.append({"amplitude": amplitude, "curvature": curvature,
                       "epsilon_rows": details, "remainder_halving_ratios": ratios})

    # A nonstationary fixture avoids inferring SGD equivalence from function identity.
    ps = {"theta": np.zeros((1, 7)), "a": np.array([-.2]), "c": np.array(.1)}
    ps["theta"][0, -1] = .7
    ys = predict(ps, xt)-1.0
    zs = split(ps, 0, vt, 0.0)
    gp, gz = gradient(ps, xt, ys), gradient(zs, xt, ys)
    clone_gradient_error = max(
        float(np.max(np.abs(gz["theta"]-gp["theta"]/2))),
        float(np.max(np.abs(gz["a"]-gp["a"][0]))),
        abs(float(gz["c"]-gp["c"])),
    )
    assert clone_gradient_error < 2e-12, ("zero clone gradient scaling", clone_gradient_error)
    original_ps = clone(ps)
    eta = .01
    sgd(ps, xt, ys, eta)
    sgd(zs, xt, ys, eta)
    expected_theta = original_ps["theta"][0]-.5*eta*gp["theta"][0]
    expected_aggregate_a = original_ps["a"][0]-2*eta*gp["a"][0]
    clone_update_error = max(float(np.max(np.abs(zs["theta"]-expected_theta))),
                             abs(float(zs["a"].sum()-expected_aggregate_a)))
    assert clone_update_error < 2e-12, ("zero clone update scaling", clone_update_error)
    assert np.array_equal(zs["theta"][0], zs["theta"][1])
    assert zs["a"][0] == zs["a"][1]
    clone_parent_prediction_difference = float(np.max(np.abs(predict(zs, xt)-predict(ps, xt))))
    assert clone_parent_prediction_difference > 1e-8, "fixture must distinguish zero clone from continue"

    return {
        "status": "passed", "namespace": namespace,
        "gradient": {"parameter_coordinates": len(finite_difference_errors),
                     "central_difference_step": delta, "max_abs_error": gradient_error},
        "splitting_matrix": {"symmetry_max_abs_error": symmetry_error,
                             "eigenpair_max_abs_error": max(eigen_errors)},
        "zero_split_prediction_max_abs_error": zero_error,
        "zero_birth_prediction_max_abs_error": birth_error,
        "zero_birth_hidden_gradient_max_abs": birth_hidden_gradient,
        "gauge": {"prediction_max_abs_error": gauge_prediction_error,
                  "matrix_max_abs_error": gauge_matrix_error,
                  "spectrum_max_abs_error": gauge_spectrum_error,
                  "split_prediction_max_abs_error": gauge_split_error},
        "signed_taylor_checks": taylor,
        "zero_clone_sgd": {"gradient_scaling_max_abs_error": clone_gradient_error,
                           "update_scaling_max_abs_error": clone_update_error,
                           "prediction_difference_from_continue": clone_parent_prediction_difference,
                           "effective_output_lr_multiplier": 2.0,
                           "effective_hidden_lr_multiplier": .5},
    }
