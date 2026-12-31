"""Bound two rates separately at the unit query price."""
from search import Search, load, SLOTS
from rates import OLD, Path, sys, np, setup, ONE, ceil, DIV
from frequency import credit
from toll import ANCHOR

CASES = [(8,2),(1,96),(1,-128)]


def check(root):
    d,*table = setup(OLD)
    data = load(root)
    hi = Search(d,table,data['outside'],True)
    lo = Search(d,table,data['common'],False)
    assert lo.trial(100)[0] > 78203*(ONE//1000)
    rebate = np.array([ceil(w)//ANCHOR+1 for w in credit(d,table[0],OLD)])
    for outside,inside in CASES:
        pay = outside*hi.outside+inside*(hi.inside if inside>0 else rebate)
        top = 0
        for h,v in enumerate(hi.v):
            s = hi.remove if h<11 else ~hi.remove
            move = np.where(s,v[SLOTS],-v[SLOTS])-pay[:,SLOTS]
            keep = np.partition(np.maximum(move,0),-6,axis=1)[:,-6:]
            top = max(top,int((hi.base[h]+keep.sum(1)).max()))
        print(outside,inside,top,top/ONE)
        if outside==8:
            assert top*100000<ONE*(38564)
        elif inside==96:
            assert top*100000<ONE*(23055)
        else:
            assert top*100000<ONE*(646581)


if __name__=='__main__':
    check(Path(sys.argv[1]))
