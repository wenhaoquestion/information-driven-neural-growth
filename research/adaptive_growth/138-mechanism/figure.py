"""Countercheck purchase timing and draw score-wise savings for Figure 1."""
from fractions import Fraction as F
import runpy
from audit import views, risk_rows, U, EXTRA, ASK, best, CODES, ROOT


def trace():
    rows = risk_rows(96)
    for i in range(1,100):
        fixed = best('Share',CODES[0],i,rows)
        late = best('Late',CODES[0],i,rows)
        (_,r), (w,s), (v,t) = views(i)
        # If the slot is paid in advance, the new pair beats a single or
        # a copy. The clue decision for a pair may still adapt to the score.
        paid = EXTRA*10000 + min(10000*rows[r][2],
                                 ASK*10000 + w*rows[s][2] + v*rows[t][2])
        assert paid-fixed[0] > 120*U
        assert (fixed[0]>late[0]) == (26<=min(i,100-i)<=36)
        assert fixed[0]>=late[0]
        yield i, F(fixed[0]-late[0],10000*U)


def recycler():
    old = runpy.run_path(str(ROOT/'../126-mechanism/policy.py'))
    z = F(1,3)
    assert old['install'](-F(17,25),F(0)) == (-z,-z)
    assert old['install'](F('.68'),F('.30')) == (z,z)
    assert old['install'](F('.9'),F('.30')) == (1,z)
    assert old['respond']((1,z),20) == ('PS',(z,z))
    assert old['respond']((z,z),20) == ('P',(z,z))


if __name__=='__main__':
    recycler()
    data = list(trace())
    assert F('.00194237') < sum(y for _,y in data)/99 < F('.00194358')
    for i,y in data:
        if y:
            print(r'\put(%d,0){\color{teal}\rule{3.1pt}{%.4fpt}}' % (4*i-2,float(y*6000)))
