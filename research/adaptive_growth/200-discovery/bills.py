"""Independent exact expectation by prediction residual and per-round rate."""
from fractions import Fraction as Q
from pathlib import Path
import json


def formula(m):
    wide = m == 'wide'
    a, b = (4, 81) if wide else (28, 63)
    delay = Q(b*b, 224**2)
    weak = Q(7*a*a, 16*224**2)
    loss = [Q(0)]*4
    bits = [Q(0)]*4
    loss[3] = 9*weak
    if wide:
        base = Q(6357, 1024)
        bits[1] = 12*Q(11, 16)
        bits[2] = 12*Q(23, 64)
        bits[3] = Q(3, 2)*(Q(15, 64)+Q(23, 512)+Q(14, 64))
        loss[3] += Q(3, 2)*Q(4*49*31**2, 64*50*224**2)
    else:
        base = Q(7221, 1024)
        for i, code in enumerate(m):
            mult = 3*(1+i)
            partial = code == 'P'
            bits[1] += 6*(Q(9, 16) if partial else 1)
            loss[1] += mult*delay*partial/8
            q = Q(11, 64) if partial else Q(1, 8)
            bits[2] += 6*(1-Q(7, 8)*(1-q))
            loss[2] += mult*delay*4*q*(1-q)/8
            if i == 0:
                change = Q(1, 8)+Q(3, 4)*q/8
                bits[3] = 3*(1-Q(7, 8)*(1-change)+change)
    return base, loss, bits


def main():
    data = json.loads(Path('execution.json').read_text())
    assert set(data) == {'CC', 'CP', 'PC', 'PP', 'wide'}
    for m, v in data.items():
        base, loss, bits = formula(m)
        p = Q(27, 28) if m == 'wide' else Q(3, 4)
        panel = v['losses']
        assert len(panel) == 4 and all(len(row) == 6 for row in panel)
        # Compute reference error for each request from its fresh and delayed coefficients.
        a, b = (4, 81) if m == 'wide' else (28, 63)
        for t, row in enumerate(panel):
            ref = 3-Q(3*112**2+9*a*a+(t > 0)*9*b*b, 224**2)
            actual = sum((1-p)*Q(x)+p*Q(y) for x, y in row)
            assert actual == ref+loss[t]
            charges = v['charges'][t]
            assert sum(Q(i) for r in charges for i in r) == bits[t]
        assert Q(v['count']) == sum(bits)
        assert Q(v['bill']) == base+sum(loss)+sum(bits)/40
        print(m, 'loss above reference', sum(loss), 'bit fee', sum(bits)/40, 'bill', v['bill'])
    low = min(Q(d['bill']) for m, d in data.items() if m != 'wide')
    assert [m for m, d in data.items() if Q(d['bill']) == low] == ['PC']
    assert Q(19083, 2560) < low < Q(7221, 1024)+Q(36, 40)
    assert Q(data['wide']['bill']) < Q(117381, 17920)


if __name__ == '__main__':
    main()
