"""Reprice the sealed policies by forward propagation under I and S."""
from collections import defaultdict
from fractions import Fraction as F

import audit
import policy as p

INSTALL = F(1, 2)
EPS = F(1, 10**40)  # exceeds both individual and accumulated rounding widths


def replay(policy, k, start=0, state=p.START, force=None):
    """Return conditional (error, extra reads) in I, S, and the prior average.

    Optionally force the first action only, then resume the same policy.
    Each state carries integer mass numerators in the two fixed worlds.
    """
    mass = {state: [1, 1]}
    denom = 1
    errors = [0, 0]
    reads = [0, 0]
    visits = 0
    prior = p.odds(state)
    for t in range(start, p.T):
        future = defaultdict(lambda: [0, 0])
        visits += len(mass)
        for s, weights in mass.items():
            a, b = p.odds(s)
            assert prior[0]*weights[0]*b == prior[1]*weights[1]*a
            act = force if force and t == start else policy[t, s][k]
            li, ls, d = audit.raw_loss(s, act)
            for w, loss in enumerate((li, ls)):
                errors[w] += (weights[w]*loss*p.SCALE) // (denom*d)
                if act == "B":
                    reads[w] += weights[w]
            for (i, j), _, _, _, n, m in audit.events(act):
                dst = future[s[0]+i, s[1]+j]
                dst[0] += weights[0]*n
                dst[1] += weights[1]*m
        mass = future
        denom *= 32
        for w in (0, 1):
            reads[w] *= 32
            assert sum(pair[w] for pair in mass.values()) == denom
    assert F(visits, p.SCALE) < EPS
    rows = [(F(errors[w], p.SCALE), F(reads[w], denom)) for w in (0, 1)]
    rows.append(tuple((prior[0]*x + prior[1]*y)/sum(prior) for x, y in zip(*rows)))
    return rows, visits


def fmt(value):
    """Certify rounding at the displayed precision, including differences."""
    text = format(value, "z.12f")
    assert format(value-4*EPS, "z.12f") == text == format(value+4*EPS, "z.12f")
    return text


def witness(policy, witnesses, k, fee):
    # The claimed first histories are either the root or an observed
    # disagreement favoring Z. Verify reach and exclude earlier requests.
    c = F(fee, 32)
    t, s = (1, (-1, 0)) if fee == 1 else (0, p.START)
    if t:
        assert (fee, 0, p.START) not in witnesses
        assert policy[0, p.START][k] == "B"
        history = sum(F(n+m, 64) for move, x, z, y, n, m in audit.events("B")
                      if x != z and y == z and move == s)
        assert history == F(1, 4)
    else:
        history = F(1)
    assert policy[t, s][k] == "B"
    bounds = witnesses[fee, t, s]
    now = p.immediate(s, c)
    penalty = now[2] - min(now[:2])
    assert penalty > 0
    print(f"request={t+1} odds={p.odds(s)} history_mass={history} penalty={penalty}")
    q = []
    for j, act in enumerate(p.ACTIONS):
        rows, _ = replay(policy, k, t, s, act)
        err, reads = rows[-1]
        bill = err + c*reads
        assert abs(bill-F(bounds[j], p.SCALE)) < EPS
        q.append(bill)
        print(f"  force={act} risk={now[j]-c*(act == 'B')} now={now[j]}"
              f" later_error={fmt(err-now[j]+c*(act == 'B'))}"
              f" later_charges={fmt(c*(reads-(act == 'B')))}"
              f" later={fmt(bill-now[j])} total={fmt(bill)}")
    assert min(q[:2]) > q[2] + EPS
    if s == p.START:
        assert q[0] == q[1] and now[0] == now[1]
    else:
        assert q[0] > q[1] + EPS and now[0] > now[1]
    gain = min(q[:2])-q[2]
    print(f"  later_saving={fmt(gain+penalty)} net_saving={fmt(gain)}")


def main():
    policy, roots, witnesses = audit.verify(short_only=False)
    # Exact action identities over the full sealed support, not inferred
    # from equality of decimal bills.
    assert all(row[0] == row[4] and row[3] in ("B", row[0])
               and row[5] in ("B", row[0]) for row in policy.values())
    audit.check_two()
    print(f"\nSeal verified for {len(policy)} decision states")
    print("Bills include the full installation charge for Always, Myopic and Plan.")
    print("arm world error extra_reads read_charge operating installed")
    for index, fee in enumerate(p.FEES):
        c = F(fee, 32)
        print(f"\nc={c} F={INSTALL}")
        bills = []
        for k, arm in enumerate(p.ARMS):
            pos = k if k < 2 else k+2*index
            rows, count = replay(policy, pos)
            print(f"{arm} first={policy[0,p.START][pos]} reached_states={count}")
            for world, (err, reads) in zip(("I", "S", "avg"), rows):
                op = err + c*reads
                bill = op + INSTALL*(k != 0)
                print(arm, world, *map(fmt, (err, reads, c*reads, op, bill)))
            bills.append(bill)
            if arm in ("One", "Plan"):
                assert abs(op-F(roots[fee if k else None], p.SCALE)) < EPS
        one, always, myopic, plan = bills
        assert plan + EPS < min(one, always, myopic)
        print(f"Plan break_even_F={fmt(one-plan+INSTALL)}")
        print("Plan savings vs One, Always, Myopic", *[fmt(v-plan) for v in bills[:3]])
        witness(policy, witnesses, 3+2*index, fee)


if __name__ == "__main__":
    main()
