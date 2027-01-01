"""Test the stored upper lines of the signed differences on a common refinement."""
from pressure import C, GRID, curves, KNOTS, np, PAD


def check():
    raw = np.loadtxt('splines.csv',delimiter=',',skiprows=1)
    fun = curves(KNOTS)
    assert np.array_equal(raw[:,0],np.arange(300,851,25)/1000)
    knots = np.unique(np.r_[GRID,C.r,(C.r[1:]+C.r[:-1])/2,raw[:,0]])
    knots = knots[(knots>=.30)&(knots<=.85)]
    # At either end of every half interval, test the feasible line
    # at the nearest original knot, including both lines at junctions.
    for s in (0,1):
        worst = np.inf
        for a,b in zip(knots,knots[1:]):
            k = np.searchsorted(C.r,(a+b)/2)
            k -= int(a+b<=C.r[k]+C.r[k-1])
            x,y = C.pair[s][k]
            for t in (a,b):
                feasible = t*x+(1-t)*y+PAD
                base = np.interp(t,GRID,fun[s])
                cap = np.interp(t,raw[:,0],raw[:,s+1])
                worst = min(worst,cap-(feasible-base)*1e6)
        assert worst>.1499
        print('Sign',1-2*s,'minimum gap pad in millionths',round(worst,5))


if __name__=='__main__':
    check()
