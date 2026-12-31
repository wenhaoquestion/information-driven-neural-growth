"""Null only. Hold both Boolean maps fixed while changing purchase coverage."""
from fractions import Fraction as F
from itertools import product

LEVELS = tuple(range(-5,6,2))


def route(i,a,b,mode):
    off = a*b < 0
    on = off and abs(a)+abs(b)>4
    query = mode=='all' or (mode=='select' and off!=on)
    active = query and 60<=i<=69
    address = on if active else off
    return query,query and address==off,address!=off


def count():
    for mode in ('never','select','all'):
        events = [route(i,a,b,mode) for i,a,b in product(range(1,100),LEVELS,LEVELS)]
        q,no,yes = (F(sum(col),len(events)) for col in zip(*events))
        assert q==no+yes
        assert q=={'never':0,'select':F(1,6),'all':1}[mode]
        assert yes==(0 if mode=='never' else F(5,297))
        print(mode,q,no,yes,*(q*t+yes for t in (0,1,4)))


if __name__=='__main__':
    count()
