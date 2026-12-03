"""Population log loss for Round 10's independent-sign synthetic laws, using no samples."""

from collections import defaultdict
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
SIGNS = (-1, 1)
PRE = 2048
POST = 10240
LAWS = {
    "stationary": (),
    "linear_1.8": (("A", 1.8),),
    "pair_0.75": (("AB", .75),),
    "pair_1.8": (("AB", 1.8),),
    "opposite_pairs_1.2": (("AB", 1.2), ("CD", -1.2)),
}


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def log_loss(p, q):
    return -p * math.log(q) - (1-p) * math.log1p(-q)


def kl(p, q):
    return p * math.log(p/q) + (1-p) * math.log((1-p)/(1-q))


def mean(values):
    values = tuple(values)
    return math.fsum(values) / len(values)


def check_close(x, y):
    assert math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-12), (x, y)


def categories(terms, full_cube):
    if full_cube:
        for offset in SIGNS:
            for signs in product(SIGNS, repeat=12):
                anchor, a, b, c, d = signs[:5]
                values = {"A": a, "AB": a*b, "CD": c*d}
                yield .4*offset + .65*anchor, tuple(values[k] for k, _ in terms)
    else:
        for offset, anchor in product(SIGNS, repeat=2):
            for signs in product(SIGNS, repeat=len(terms)):
                yield .4*offset + .65*anchor, signs


def calculate(terms, full_cube=False):
    rows = [(h, z, sigmoid(h + sum(beta*x for (_, beta), x in zip(terms, z, strict=True))))
            for h, z in categories(terms, full_cube)]
    optimum = mean(log_loss(p, p) for _, _, p in rows)
    views = {}
    for k in range(len(terms)+1):
        for subset in combinations(range(len(terms)), k):
            key = "+".join(terms[j][0] for j in subset) or "none"
            groups = defaultdict(list)
            for h, z, p in rows:
                groups[h, tuple(z[j] for j in subset)].append(p)
            q = {g: mean(ps) for g, ps in groups.items()}
            losses, distances, plugin_losses = [], [], []
            for h, z, p in rows:
                conditional = q[h, tuple(z[j] for j in subset)]
                plugin = sigmoid(h + sum(terms[j][1]*z[j] for j in subset))
                losses.append(log_loss(p, conditional))
                distances.append(kl(p, conditional))
                plugin_losses.append(log_loss(p, plugin))
            risk, plugin_risk = mean(losses), mean(plugin_losses)
            check_close(risk - optimum, mean(distances))
            check_close(risk, math.fsum(len(groups[g])*log_loss(prob, prob) for g, prob in q.items()) / len(rows))
            assert risk >= optimum-1e-12 and plugin_risk >= risk-1e-12
            views[key] = dict(conditional_risk=risk, conditional_excess=risk-optimum,
                              plugin_risk=plugin_risk, plugin_excess=plugin_risk-optimum,
                              conditional_probabilities=[
                                  dict(h=h, revealed_signs=list(z), q=v) for (h, z), v in sorted(q.items())])
    return optimum, views


def main():
    output = {"brief_sha256": hashlib.sha256((HERE.parent/"BRIEF.md").read_bytes()).hexdigest(),
              "pre_onset_scored": PRE, "post_onset_scored": POST,
              "units": "nats per post-onset case, except explicitly multiplied horizons", "laws": {}}
    warm_risk, _ = calculate(())
    for name, terms in LAWS.items():
        optimum, views = calculate(terms)
        independent, full_views = calculate(terms, full_cube=True)
        check_close(optimum, independent)
        for key, view in views.items():
            for field in ("conditional_risk", "conditional_excess", "plugin_risk", "plugin_excess"):
                check_close(view[field], full_views[key][field])
            for a, b in zip(view["conditional_probabilities"], full_views[key]["conditional_probabilities"], strict=True):
                assert (a["h"], a["revealed_signs"]) == (b["h"], b["revealed_signs"])
                check_close(a["q"], b["q"])
        full_key = "+".join(term for term, _ in terms) or "none"
        check_close(views[full_key]["conditional_excess"], 0.)
        check_close(views[full_key]["plugin_excess"], 0.)
        none = views["none"]
        result = dict(terms=dict(terms), full_oracle_risk=optimum,
                      full_oracle_expected_12288_loss=PRE*warm_risk+POST*optimum, views=views,
                      conditional_never_revealed_excess_10240=POST*none["conditional_excess"],
                      warm_never_revealed_excess_10240=POST*none["plugin_excess"])
        if len(terms) == 2:
            one = views["AB"]
            check_close(one["conditional_risk"], views["CD"]["conditional_risk"])
            check_close(one["plugin_risk"], views["CD"]["plugin_risk"])
            # Both sign patterns occur at every anchor and offset. Changing
            # the sign of the second coefficient permutes the full cube.
            same_sign, same_views = calculate((("AB", 1.2), ("CD", 1.2)))
            check_close(same_sign, optimum)
            for key, view in views.items():
                check_close(view["conditional_risk"], same_views[key]["conditional_risk"])
            result["conditional_information_of_first_reveal"] = none["conditional_risk"] - one["conditional_risk"]
            result["conditional_information_of_second_reveal"] = one["conditional_risk"] - optimum
            check_close(result["conditional_information_of_first_reveal"] +
                        result["conditional_information_of_second_reveal"], none["conditional_excess"])
        output["laws"][name] = result
    pair = output["laws"]["pair_1.8"]
    linear = output["laws"]["linear_1.8"]
    check_close(pair["full_oracle_risk"], linear["full_oracle_risk"])
    check_close(pair["views"]["none"]["conditional_excess"], linear["views"]["none"]["conditional_excess"])
    (HERE/"oracle_laws.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
