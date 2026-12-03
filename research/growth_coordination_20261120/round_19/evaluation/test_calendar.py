"""Check direct four-state updates and the high-index hour cell on partial releases."""
import unittest
from types import SimpleNamespace

import numpy as np

from joint_calendar import CALENDARS,Calendar


class PairedCalendarTest(unittest.TestCase):
    def test_high_cell_partial_and_group_transition(self):
        cells=np.array([71]*7,dtype=np.uint8)
        january=SimpleNamespace(cells=cells,month_index=2018*12)
        february=SimpleNamespace(cells=cells,month_index=2018*12+1)
        april=SimpleNamespace(cells=cells,month_index=2018*12+3)
        labels=np.array([(0,0),(1,0),(0,1),(1,1),(1,0),(-1,1),(0,-1)],dtype=np.int8)
        pooled=(np.array([1,2,1,1])+.5)/7
        shrink=(np.array([1,2,1,1])+32*pooled)/37
        for mode in CALENDARS:
            calendar=Calendar(mode)
            np.testing.assert_array_equal(calendar.issue(0,january),np.full((7,4),.25))
            np.testing.assert_array_equal(calendar.issue(1,january),np.full((7,4),.25))
            rec=calendar.release(0,labels)
            self.assertEqual(rec["states"],[1,2,1,1])
            self.assertEqual(calendar.pooled[71].tolist(),[1,2,1,1])
            self.assertTrue(np.all(calendar.pooled[:71]==0))
            for t,month,expected in ((2,february,shrink if mode in ("base","product") else pooled),(3,april,pooled)):
                if mode=="product":
                    n,s=expected[1]+expected[3],expected[2]+expected[3]
                    expected=np.array([(1-n)*(1-s),n*(1-s),(1-n)*s,n*s])
                np.testing.assert_allclose(calendar.issue(t,month),np.tile(expected,(7,1)),rtol=0,atol=1e-15)
                calendar.release(t-1,np.full((7,2),-1,dtype=np.int8))


if __name__=="__main__":unittest.main()
