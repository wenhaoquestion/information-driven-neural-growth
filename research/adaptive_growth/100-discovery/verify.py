"""Independent moment check of the two witnesses and comparison with pinned controls."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

C = Q(5199, 784)
R = Q(3, 4)
P = Q(1, 8)
FEE = Q(1, 40)
W = Q(6357, 1024)
D = 224**2


def read(path, digest=None):
    raw = Path(path).read_bytes()
    if digest:
        assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def final_sum():
    # The receiver knows two old signs. Group all possible raw pairs by sum.
    signs = (-1, 1)
    law = lambda a, b: 1-P if a == b else P
    loss = bits = mass = 0
    for a, b in product(signs, repeat=2):
        sums = (-2, 0, 2)
        probs, values = dict.fromkeys(sums, 0), dict.fromkeys(sums, 0)
        for x, y in product(signs, repeat=2):
            p = law(x, a)*law(y, b)
            probs[x+y] += p
            values[x+y] += p*(112*x+81*y)
        short = max(sums, key=probs.get)
        assert short == a+b and sum(probs.values()) == 1
        for x, y, lost in product(signs, signs, (False, True)):
            p = law(x, a)*law(y, b)*(P if lost else 1-P)/4
            sent = x+(b if lost else y)
            bits += p*(sent != short)
            loss += p*(112*x+81*y-values[sent]/probs[sent])**2
            mass += p
    assert mass == 1
    return bits, loss


def check_bills(bills):
    var = 1-R**2
    # At t=3 one weak current even term and two weak odd terms per block.
    odd = (1-P)*var+P*(1-R**4)
    rate, cost = final_sum()
    t3 = 3*(4**2*(var+2*odd)+81**2*P*2*(1-R)+cost)/D
    for name in ('Early', 'Late'):
        early = name == 'Early'
        missing = P if early else Q(0)
        lag = (1-missing)*var+missing*(1+R**2)
        t1 = 3*missing*81**2/D
        t2 = 3*P*(81**2*lag+2*4**2*var)/D
        # If no first-component change, pay for a second-component difference.
        first = 6+6*(P+(1-P)/2 if early else 1)
        second = 6*(2*P+(1-P)*(P+(1-missing)*P+missing/2))
        row = bills[name]
        assert list(map(Q, row['seconds_by_request'])) == [0, first, second, 3*rate]
        assert list(map(Q, row['excess_by_request'])) == [0, t1, t2, t3]
        assert Q(row['bill']) == W+t1+t2+t3+FEE*(first+second+3*rate)
    assert C < Q(bills['Early']['bill']) < Q(bills['Late']['bill'])


def main():
    cert = read('64/certificate.json',
                'df00dd519a2cbb2d981a84dbc402c465924668155185cff532fc223f53470c06')
    wide = read('88/layouts.json',
                '7449f79f874733139da03a67f28ff7c7269cc3119d67c6774f28570f5e6fb6bf')
    control = read('88/bills.json',
                   '648e9fd5969a03c20f2360ef9564629063f453b5a1b531a4528dc782b1aa9e29')
    one = cert['summary']
    freq = Q(7, 32)
    one_min = freq*(Q(one['joint_min'])-C)
    assert one_min == Q(one['saving'][0]) > 0
    assert Q(control['full']['k3']['bill']) == W+FEE*Q(135, 8) < C
    assert Q(control['switch_111']['bill']) == Q(wide['require_edit'][3]) == C
    assert all(Q(a) < Q(b) for a, b in zip(control['plain'][:3], wide['require_edit']))
    assert Q(wide['other_editable']) > Q(2355, 448)
    bills = read('bills.json')
    check_bills(bills)
    early = bills['Early']
    upper = Q(early['bill'])
    bound = read('bound.json')
    low = list(map(Q, bound['cap_two']['storage']))
    lower = min(max(a, Q(row[1])) for a, row in zip(low, wide['storage']))
    assert lower < C < upper
    gap = freq*(upper-C)
    assert gap < one_min < Q(wide['other_editable'])-Q(one['editable'][1])
    fixed_upper = Q(one['editable'][1])+gap
    assert fixed_upper < Q(wide['other_fixed'])
    # Uniform-width and high-price alternatives need only the plain editable witness.
    other_gap = Q(wide['other_editable'])-Q(2355, 448)

    def margin(name):
        advantage = freq*(min(map(Q, bound[name]['storage']))-C)
        assert 0 < advantage < other_gap
        return advantage

    early_limit = (C-Q(early['loss'])-Q(early['storage']))/Q(early['seconds'])
    fixed_margin = margin('fixed_through_t2')
    high_margin = margin('higher_price')
    data = dict(conditional_stay=[lower, upper], conditional_edit=C,
                cap_two_saving=[0, gap], cap_one_saving_lower=one_min,
                saving_reduction_lower=one_min-gap, uncapped_saving=0,
                fixed_upper=fixed_upper, editable_upper=one['editable'][1],
                early_uniform_saving_lower=fixed_margin,
                needed_short_words=fixed_margin/(freq*FEE),
                tie_through=early_limit, strict_by=Q(23, 500),
                higher_saving_lower=high_margin)
    assert 0 < early_limit < FEE
    Path('comparison.json').write_text(json.dumps(data, indent=2, default=str)+'\n')
    print('Per-request moments, controls, and all gap comparisons verified.')


if __name__ == '__main__':
    main()
