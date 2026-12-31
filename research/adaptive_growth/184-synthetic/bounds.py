"""Lower bound with free last-pair disclosure and first-pair reoptimization."""
from fractions import Fraction as F

from design import HERE, verify, STOCK, Q, FEE, SPOT, EPS, c, opening_mean, public
from score import dec, interval


def root(graph, terminal):
    # Constant B and first-request terms cancel under the unique public opening.
    # Price a spend by adding the change in the modified terminal value.
    prices = {"N": None}
    for j in (1, 2, 3):
        prices[j] = SPOT+terminal[j-1]-terminal[j]
    starts = {}
    for s in c.OFFSETS:
        values = public.solve(graph, c.model(graph, s), s, prices, {}, 3)
        starts[s] = values[s, 3]
    return terminal[3]+opening_mean(graph, starts)


def read(label):
    rows = (HERE/"results.txt").read_text().splitlines()
    line, = [r for r in rows if r.startswith(label+" [")]
    return tuple(map(F, line.split("[")[1].split("]")[0].split(", ")))


def main():
    receipt, graph, _, rows, _, excess = verify()
    prior = list(map(F, receipt["priors"][1]))
    assert min(prior) > 0
    # At this reference distribution the public relaxation of any other
    # opening has a larger gap than this pointwise lower bound.
    penalty = excess[2]-EPS
    assert penalty > 0
    terminal = [rows[2, k][0] for k in STOCK]
    base = root(graph, terminal)
    gains = []
    for k in STOCK:
        surcharge = int(penalty/prior[k])
        changed = terminal.copy()
        changed[k] += surcharge
        candidate = root(graph, changed)
        bound = F(candidate-base-2*EPS, Q)
        gains.append(bound)
        print("balance", k, "added terminal cost", dec(F(surcharge, Q), 15),
              "reoptimized lower bound on premium", dec(bound, 15))
    premium = min(*gains, F(rows[3, 3][3]-EPS, Q))
    assert premium > 0
    # Use only outward-rounded published endpoints for the final subtractions.
    for name, amount in (("public", F(rows[3, 3][0], Q)+3*FEE),
                         ("separate", 3*(F(rows[1, 1][0], Q)+FEE)),
                         ("binding", 3*F(rows[1, "binding"][0], Q))):
        lo, hi = read(name)
        assert lo <= amount and amount+F(EPS, Q) <= hi
    p, upper_public = read("public")
    lo, hi = p+premium, read("feasible private")[1]
    assert p < upper_public < lo <= hi < read("binding")[0] < read("separate")[0]
    print("private optimum", interval(lo, hi))
    for name in ("binding", "separate"):
        left, right = read(name)
        print("saving vs", name, interval(left-hi, right-lo))
    print("disclosure premium", interval(premium, hi-p))
    print("fraction of binding saving retained",
          interval((read("binding")[0]-hi)/(read("binding")[1]-p),
                   (read("binding")[1]-lo)/(read("binding")[0]-upper_public)))


if __name__ == "__main__":
    main()
