"""Exact finite-block forward-gate probability for a prespecified oracle on the four-cell design."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGMOID = lambda x: 1 / (1 + math.exp(-x))


def binomial(n, p):
    return [math.comb(n,k) * p**k * (1-p)**(n-k) for k in range(n+1)]


def price(n_left, n_right, law):
    # Orient each physical outcome toward the sign of the crossed offset.
    b = (SIGMOID(.5) + SIGMOID(-1.5)) / 2
    source = (b, 1-b)
    truth = (SIGMOID(.5), SIGMOID(1.5)) if law == 'interaction' else source
    counts = (n_left, n_right)
    weights, evidence = [], []
    for n, p, r in zip(counts, source, truth):
        v = SIGMOID(math.log(p/(1-p))+1.)
        weights.append(binomial(n,r))
        evidence.append([k*math.log(v/p)+(n-k)*(math.log1p(-v)-math.log1p(-p)) for k in range(n+1)])
    assert all(abs(math.fsum(w)-1)<1e-12 for w in weights)
    gate = math.log(20.)
    mass = math.fsum(pa*pb for a,pa in enumerate(weights[0]) for b,pb in enumerate(weights[1])
                     if evidence[0][a]+evidence[1][b] >= gate)
    expected = math.fsum(p*g for w,e in zip(weights,evidence) for p,g in zip(w,e))
    if law=='calibrated_null':
        assert mass <= math.exp(-gate) + 1e-12
    return dict(truth=law, visible_by_Z=counts, expected_forward_gain=expected, pass_probability=mass)


if __name__ == '__main__':
    table = [price(n,n,law) for n in (0,8,16,32,48,64,80,96,112,128)
             for law in ('interaction','calibrated_null')]
    pop = json.loads((HERE/'population_witness.json').read_bytes())
    assert abs(table[-2]['expected_forward_gain']/256-pop['gain_over_ideal_bank']['crossed_grid']) < 1e-13
    (HERE/'validation_power.json').write_text(json.dumps(table,indent=2)+'\n')
    print([r for r in table if r['visible_by_Z']==(96,96)])
