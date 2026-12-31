"""Exact threshold tests. Curves below are consistency examples, never service witnesses."""
from fractions import Fraction as Q
from pathlib import Path
import json
from prefix import A, L, G, C, F, ASK, ROWS, BOUNDS, MAPS, expand


def read(file):
    return json.loads(Path(file+'.json').read_text())


def witness(p):
    return Q(ROWS[str(p)]['witness'])


def control(vlo):
    other = min(Q(MAPS['rules'][expand(i)]['other']) for i in range(16))
    assert Q(ROWS['7/22']['stay']) == witness('7/22')
    z = [Q(3, 16)+(11*witness('7/22')+5*x)/16 for x in (vlo, witness('9/10'))]
    x = Q(3, 16)+(5*witness('1/10')+11*Q(read('prices')['15/22']['minima']['floor']))/16
    blind = Q(3, 16)+Q(ROWS['1/2']['stay'])
    assert z[1] < min(other, x, blind)
    return dict(no_reply=z, opposite_floor=x, other_start=other, blind=blind,
                strict_gap=min(other, x, blind)-z[1])


def examples(vlo):
    # A quadratic joining the same endpoints at two hypothetical curvatures.
    # Concavity after removing the mandatory opening and all cited endpoint
    # intervals still allow either decision. No attainability assertion.
    t, h = Q('7.5'), Q('6.644')
    gain = Q(7, 32)*(h-C)
    assert G[0] < gain < G[1]
    a, b = Q(3, 4), Q(27, 28)
    limits = read('prior/248-discovery/prices')
    floors = {a: Q(limits['3/4']['minima']['floor']), b: Q('6.631456550625'),
              Q(9, 10): vlo, Q(27, 32): Q(limits['27/32']['minima']['floor']),
              Q(45, 52): Q(ROWS['45/52']['stay'])}
    ans = []
    for k in (8, 12):
        assert k >= Q(9, 4)
        values = {q: (t*(b-q)+h*(q-a))/(b-a)+k*(q-a)*(b-q) for q in floors}
        assert all(v >= floors[q] and v <= witness(q) for q, v in values.items())
        u, v = values[Q(27, 32)], values[Q(9, 10)]
        bills = [(16*u-9*t-7*h)/32, A+(10*v-3*t-7*h)/32, L]
        gap = min(bills)+gain-L
        assert gap < 0 if k == 8 else gap == gain
        ans.append(dict(curvature=k, values={str(q): v for q, v in values.items()},
                        fixed_excesses=bills, J=gap, gain=max(Q(0), gap)))
    return ans


def main():
    vlo = Q(read('service')['floor'])
    skip = control(vlo)
    t, h = witness('3/4'), witness('27/28')
    h1 = (10*vlo-3*t-7*h)/32
    h3 = Q(BOUNDS['high_threshold'][0])/2
    assert 0 < 5*ASK/16 < h1 < A < L
    assert h3 < min(L-G[1], A+h1)
    assert L-A > 5*ASK/16
    parity = A+(10*vlo-3*t-7*C)/32-L
    threshold = (10*vlo-7*C-32*(L-A))/3
    assert threshold > Q('7.493054')
    required = [(9*t+7*C+32*L)/16, (3*t+7*C+32*(L-A))/10]
    assert required[1] < Q('6.971154')
    tests = []
    for fee in (Q(0), ASK):
        fixed = [F[0]+fee+h3, F[1]+fee+L]
        # With the prefix tree, even the best edit gives up at least L-G.
        tests.append(dict(c=fee, common_bounds_any_delay=fixed,
                          reply_saving_floor=skip['no_reply'][0]-fixed[1],
                          gain_lower=0, gain_upper=G[1],
                          full_gain_at_free_delay=G,
                          prefix_premium_lower=h3))
    decision = dict(control=skip, low=[A, L], H1_floor=h1, H3_floor=h3,
                    parity_margin_floor=parity, parity_t_required=threshold,
                    sufficient_strict_floors=required, gain_full=G,
                    full_cutoff=[16*g/7 for g in G],
                    prefix_cutoff_cap=16*G[1]/5,
                    conditional_cutoff=[16*g/5 for g in G], tests=tests,
                    interval_stress_only=examples(vlo))
    Path('decision.json').write_text(json.dumps(decision, default=str, indent=2)+'\n')
    for name, v in {**skip, **decision, **tests[1]}.items():
        if isinstance(v, Q):
            print(name, float(v))
        if isinstance(v, (list, tuple)) and isinstance(v[0], Q):
            print(name, list(map(float, v)))
    print('Exact decision inequalities and both interval stress tests passed.')


if __name__ == '__main__':
    main()
