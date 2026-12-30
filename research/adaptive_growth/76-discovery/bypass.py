"""Trace the extra counterchecks and integrate projection errors on all prefixes."""
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITES = range(6)
DEN = 60  # internal sign estimates have denominators 4 or 15
FULL = Q(6357, 1024)
SWITCH = Q(5199, 784)


def routing(law, signals):
    """Each message component is a sign or a Boolean. Site numbers wrap mod six."""
    registers = [()]*6
    extras, errors = [], []
    for t, fresh in enumerate(signals):
        used = 0
        for hop in (1, 2):
            inbox = [None]*6
            for i in SITES:
                r = registers[i]
                if t == 0:
                    msg = (fresh[i],) if hop == 1 else first[i]
                elif law == 'short3' and t == 3:
                    msg = (r[1] if i % 2 else fresh[i],) if hop == 1 else first[i]
                elif law == 'or' and t == 2:
                    if i % 2:
                        y0, y1, v0, v1, _ = r
                        flag = (y1 != fresh[i]) | (v0 != v1)
                        msg = (flag,) if hop == 1 else (np.where(flag, fresh[i], first[i][0]),)
                    else:
                        msg = (fresh[i],) if hop == 1 else first[i]
                elif law == 'or' and t == 3:
                    msg = (fresh[i],) + r[:(2 if i % 2 else 3)] if hop == 1 else first[i]
                elif hop == 1:
                    msg = (fresh[i],) if t == 1 and i == law else (fresh[i], r[1])
                else:
                    msg = first[i]
                used += len(msg)-1
                inbox[(i+1) % 6] = msg
            if hop == 1:
                first = inbox
        extras.append(used)
        new, loss = [], 0
        for i in SITES:
            r, a, b = registers[i], first[i], inbox[i]
            if t == 0:
                new.append((fresh[i], b[0]))
                continue
            # Scale by 224*DEN. The full reference is computed separately below.
            if law == 'or' and t == 2:
                if i % 2:
                    y0, y1, v0, v1, w0 = r
                    factor = np.where(b[0], -4, 60)
                    guess = 112*DEN*a[0] + factor*(4*v1+81*w0)
                    keep = (b[0], v1, y0, y1)
                else:
                    x1, y1, u0, v0 = r
                    flag = a[0]
                    x = np.where(flag, 45*x1, DEN*b[0])
                    y = np.where(flag, b[0], y1)
                    v = np.where(y != y1, 45*v0, DEN*np.where(flag, -v0, v0))
                    guess = 4*(x+DEN*y)+81*(45*u0+v)
                    keep = (flag, y, np.where(flag, x1, b[0]))
            elif law == 'or' and t == 3:
                if i % 2:
                    _, _, own0, own1 = r
                    _, flag, previous = b
                    w = np.where(own0 != own1, 45*previous, DEN*np.where(flag, -previous, previous))
                    guess = DEN*(112*a[0]+4*b[0])+81*w
                else:
                    _, flag, v, u = b
                    guess = 4*DEN*(a[0]+b[0])+81*(DEN*v+np.where(flag, 45*u, DEN*u))
                keep = ()
            elif law == 'short3' and t == 3:
                if i % 2:
                    guess = DEN*(112*a[0]+81*b[0])+4*45*r[1]
                else:
                    guess = 4*(45*r[0]+DEN*b[0])+81*(DEN*a[0]+45*r[3])
                keep = ()
            else:
                old_a = a[1] if len(a) == 2 else 0
                old_b = b[1] if len(b) == 2 else 0
                if i % 2:
                    guess = DEN*(112*a[0]+4*b[0]+81*old_b)
                else:
                    guess = DEN*(4*(a[0]+b[0])+81*(old_a+old_b))
                if law == 'or' and t == 1:
                    keep = ((r[0], fresh[i], r[1], b[0], old_b) if i % 2
                            else (b[0], a[0], old_b, old_a))
                else:
                    keep = (a[0], b[0], old_a, old_b)
            assert len(keep) <= 6
            new.append(keep)
            past = signals[t-1]
            if i % 2:
                ref = 112*fresh[i-1]+4*fresh[i-2]+81*past[i-4]
            else:
                ref = 4*(fresh[i-1]+fresh[i-2])+81*(past[i-3]+past[i-4])
            loss = loss + (guess-DEN*ref).astype(np.int64)**2
        registers = new
        if t == 0:
            continue
        errors.append(loss)
    return extras, errors


def integrate(law):
    nums = np.arange(2**18)
    paths = (2*((nums[None, :] >> np.arange(18)[:, None]) & 1)-1).astype(np.int32)
    first = paths.reshape(3, 6, -1)
    flips = (first[1:] != first[:-1]).sum(axis=(0, 1))
    excess = [Q(0)]*3
    # All current signs at t=3 cancel except in short3. Each short3 output
    # error depends on exactly one t=3 sign, so its marginal flip law suffices.
    for copy, m in ([(1, 7), (-1, 1)] if law == 'short3' else [(1, 8)]):
        slots, errors = routing(law, [*first, copy*first[2]])
        for j, error in enumerate(errors):
            weighted = sum(int(error[flips == n].sum())*7**(12-n) for n in range(13))
            excess[j] += Q(weighted*m, 8*64*8**12*(224*DEN)**2)
    bill = FULL + sum(excess)
    assert bill < SWITCH
    return dict(extra=slots, excess=excess, base=bill, price=(SWITCH-bill)/sum(slots))


def main():
    sha, name = (HERE/'bypass.sha256').read_text().split()
    assert sha256((HERE/name).read_bytes()).hexdigest() == sha
    results = {str(key): integrate(key) for key in [*SITES, 'short3', 'or']}
    assert results['short3']['extra'] == [0, 12, 12, 0]
    assert results['or']['extra'] == [0, 12, 0, 30]
    for i in SITES:
        assert results[str(i)]['extra'] == [0, 10, 12, 12]
        assert results[str(i)]['excess'][0] == (1+i % 2)*Q(81, 224)**2
    print(json.dumps(results, default=str))
    (HERE/'bypass.json').write_text(json.dumps(results, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
