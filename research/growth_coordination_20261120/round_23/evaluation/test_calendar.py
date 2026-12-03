from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "prototype"))
sys.path.insert(0, str(HERE.parents[1] / "round_21/prototype"))
from direct_calendar import CALENDARS, Calendar, month_index, panel


class DirectCalendarFixture(unittest.TestCase):
    def test_first_due_and_rolling(self):
        first = month_index(2014, 1)
        tables = {name: Calendar(name) for name in CALENDARS}
        history = []
        sums = np.zeros((12, 72, 2), np.int64)
        joint = np.zeros((12, 72, 4), np.int64)
        for t in range(9):
            b = panel(first+t)
            for name, table in tables.items():
                original = table.issue(t,b)
                cells = b.cells.astype(int)
                pooled, quarter, month = sums.sum(axis=0), sums[t//3*3:t//3*3+3].sum(axis=0), sums[t]
                p0 = (pooled[:,1]+1)/(pooled.sum(axis=1)+2)
                if name == "rolling":
                    used = history[-4:]
                    m = (1+sum(k for _,k in used))/(2+sum(n for n,_ in used))
                elif name == "pooled":
                    m = p0[cells]
                else:
                    counts = quarter if name=="base" else month
                    m = ((counts[:,1]+32*p0)/(counts.sum(axis=1)+32))[cells]
                jp = joint.sum(axis=0); jg = joint[t//3*3:t//3*3+3].sum(axis=0)
                aux = ((jg+32*(jp+0.5)/(jp.sum(axis=1)[:,None]+2))/(jg.sum(axis=1)[:,None]+32))[cells]
                np.testing.assert_allclose(original.auxiliary,aux,rtol=0,atol=1e-15)
                np.testing.assert_allclose(original.marginal,m,rtol=0,atol=1e-15)
                a=original.probabilities
                np.testing.assert_allclose(a[:,1]+a[:,3],m,rtol=0,atol=2e-15)
                for lo,hi in ((0,2),(1,3)):
                    np.testing.assert_allclose(a[:,hi]/(a[:,lo]+a[:,hi]),aux[:,hi]/(aux[:,lo]+aux[:,hi]),rtol=0,atol=2e-15)
            ix=np.arange(len(b.cells))
            north=np.where(ix%4==0,-1,((ix+t)%5==0).astype(int))
            south=np.where(ix%7==0,-1,(ix%3==0).astype(int))
            if t==4:north[:]=-1
            y=np.column_stack((north,south)).astype('i1')
            for tbl in tables.values():tbl.release(t,y)
            for cell,a,bval in zip(b.cells,north,south):
                if a>=0:sums[t,cell,a]+=1
                if min(a,bval)>=0:joint[t,cell,a+2*bval]+=1
            history.append((int(np.sum(north>=0)),int(np.sum(north==1))))


if __name__=="__main__":
    unittest.main()
