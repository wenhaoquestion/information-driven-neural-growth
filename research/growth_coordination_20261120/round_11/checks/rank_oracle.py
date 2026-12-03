"""Closed-form one-edge logistic population fit for both registered disjoint laws."""

from decimal import Decimal as D, getcontext
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SIGNS = (-1, 1)
OFFSET, ANCHOR, AB = D(".4"), D(".65"), D("1.2")
ONE = D(1)
POST = 10240


def mean(values):
    values = tuple(values)
    return sum(values, D(0))/len(values)


def sigmoid(t):
    return ONE/(ONE+(-t).exp())


def loss(p, q):
    return -p*q.ln() - (ONE-p)*(ONE-q).ln()


def entropy(p):
    return loss(p, p)


def fit(secondary, keep_ab=True):
    kept, hidden = (AB, -secondary) if keep_ab else (-secondary, AB)
    # For K=+1 and U=s solve the two score equations separately.
    cosh = (OFFSET.exp() + (-OFFSET).exp())/2
    t = {}
    for s in SIGNS:
        r = mean(sigmoid(OFFSET*b+ANCHOR+kept*s+hidden*v) for b, v in product(SIGNS, repeat=2))
        a = cosh*(2*r-1)
        t[s] = ((a+(a*a+4*r*(1-r)).sqrt())/(2*(1-r))).ln()
        assert abs(mean(sigmoid(OFFSET*b+t[s]) for b in SIGNS)-r) < D("1e-60")
    anchor, beta = (t[1]+t[-1])/2, (t[1]-t[-1])/2
    rows = []
    for b, k, u, v in product(SIGNS, repeat=4):
        base = OFFSET*b
        p = sigmoid(base + ANCHOR*k + kept*u + hidden*v)
        qa = sigmoid(base + anchor*k + beta*u)
        conditional = mean(sigmoid(base + ANCHOR*k + kept*u + hidden*w) for w in SIGNS)
        warm = sigmoid(base + ANCHOR*k + kept*u)  # Retaining actual kept coefficient.
        rows.append((base, (1,k,u), p, qa, conditional, warm))
    truth, fitted, reduced, plugin = (
        mean(loss(row[2], row[field]) for row in rows) for field in (2, 3, 4, 5))
    g = [mean((row[3]-row[2])*row[1][j] for row in rows) for j in range(3)]
    curvature = min(row[3]*(1-row[3]) for row in rows)  # E[xx^T]=I.
    assert max(map(abs,g)) < D("1e-60") and curvature > 0
    # A feasible Bernoulli-entropy dual witness: subtract the discrepancy
    # in score moments by orthogonality of the three design columns.
    cert = []
    for base, x, p, qa, _, _ in rows:
        r = qa - sum(xj*gj for xj, gj in zip(x, g, strict=True))
        assert 0 < r < 1
        cert.append((x, p, r, entropy(r)+(r-p)*base))
    assert max(abs(mean((r-p)*x[j] for x,p,r,_ in cert)) for j in range(3)) < D("1e-60")
    dual_gap = abs(fitted-mean(r[3] for r in cert))
    assert dual_gap < D("1e-60") and truth < reduced < fitted < plugin
    return {
        "intercept": 0., "anchor": float(anchor), "pair": float(beta),
        "sparse_factor_magnitude": float(abs(beta).sqrt()),
        "bayes_risk": float(truth), "fitted_risk": float(fitted),
        "conditional_risk": float(reduced), "retained_coefficient_risk": float(plugin),
        "conditional_excess": float(reduced-truth), "fitted_excess": float(fitted-truth),
        "retained_coefficient_excess": float(plugin-truth),
        "cost_above_unrestricted_conditioning": float(fitted-reduced),
        "improvement_on_retaining_coefficients": float(plugin-fitted),
        "fitted_excess_over_post_onset_horizon": float(POST*(fitted-truth)),
        "max_abs_score": float(max(map(abs,g))), "hessian_eigenvalue_lower_bound_at_fit": float(curvature),
        "absolute_duality_gap": float(dual_gap),
    }


def main():
    getcontext().prec = 75
    previous = json.loads((HERE/"capacity.json").read_text())
    output = {"decimal_digits": getcontext().prec, "post_onset_visits": POST, "laws": {}}
    for name, secondary in (("weak_disjoint", D(".6")), ("strong_disjoint", D("1.2"))):
        ab, cd = fit(secondary), fit(secondary, keep_ab=False)
        lower, warm_upper = previous[name]["per_visit"]
        assert abs(warm_upper-ab["retained_coefficient_excess"]) < 1e-14
        assert lower < ab["fitted_excess"] < warm_upper
        assert cd["fitted_excess"] >= ab["fitted_excess"]
        output["laws"][name] = {
            "fit_AB": ab, "fit_CD_check": cd, "previous_rank_one_lower": lower,
            "new_rank_one_bounds_per_visit": [lower, ab["fitted_excess"]],
            "new_rank_one_bounds_over_post_onset_horizon": [POST*lower, ab["fitted_excess_over_post_onset_horizon"]],
        }
    (HERE/"rank_oracle.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
