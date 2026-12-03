"""The calendar fixture uses invented settlements without opening source records."""
from datetime import timedelta, timezone
import unittest

import numpy as np

from calendar_base import CalendarBase, PREDICATES, calendar_panel, month_index


class CalendarFixture(unittest.TestCase):
    def test_real_calendar_only(self):
        march=calendar_panel(month_index(2002,3))
        april=calendar_panel(month_index(2002,4))
        october=calendar_panel(month_index(2002,10))
        self.assertEqual((march.nonexistent,april.nonexistent,october.ambiguous),(0,1,1))
        self.assertEqual(len(april.stamps),30*24-1)
        self.assertEqual(len(october.stamps),31*24-1)
        self.assertFalse(any(x.day==27 and x.hour==1 for x in october.stamps))
        self.assertTrue(all(a.astimezone(timezone.utc)<b.astimezone(timezone.utc)
                            for a,b in zip(october.stamps,october.stamps[1:])))
        d=next(i for i,x in enumerate(march.stamps) if x.weekday()==6 and x.hour==7)
        self.assertEqual(list(march.bits[d]),[1]*7+[0]*16+[1]*2+[0]*9+[0,0,1])
        self.assertEqual(march.cells[d],3*7+2)
        self.assertEqual(tuple(PREDICATES[-3:]),("working_day","saturday","sunday"))
        self.assertEqual(april.accounting()["calendar_array_bytes"],38*len(april.stamps))

    def test_historical_cutoff_zero_season_and_quarter(self):
        first=month_index(2000,1)
        panels=[calendar_panel(first+i) for i in range(13)]
        state=CalendarBase()
        observed=0
        originals=[]
        for idx,panel in enumerate(panels):
            if idx>=2:
                old=panels[idx-2]
                labels=np.full(len(old.stamps),-1,dtype=np.int8)
                if idx==2:
                    loc=np.flatnonzero(old.cells==0)[:3]
                    labels[loc]=[0,1,1]
                    observed=3
                state.release(old, labels)
            result=state.issue(panel)
            i=int(np.flatnonzero(panel.cells==0)[0])
            if idx<2:
                self.assertTrue(np.all(result.seasonal==.5) and np.all(result.quarter==.5))
            else:
                base=(2+.5)/(observed+1)
                smooth=(2+32*base)/(3+32)
                self.assertEqual(result.cell72[i],base)
                self.assertEqual(result.seasonal[i],smooth if idx==12 else base)
                self.assertEqual(result.quarter[i],smooth if idx in (2,12) else base)
            originals.append(result)
        self.assertTrue(np.all(originals[0].seasonal==.5))
        with self.assertRaises(ValueError):
            originals[0].cell72[0]=.2
        stats=state.accounting()
        self.assertEqual(stats["state_array_bytes"],17*72*16)
        self.assertEqual(stats["by_policy"]["seasonal"]["state_array_bytes"],13*72*16)
        self.assertEqual(stats["by_policy"]["quarter"]["count_additions"],12)
        self.assertEqual(stats["by_policy"]["cell72"]["count_additions"],6)
        self.assertEqual(stats["shared"]["count_additions"],18)
        self.assertEqual(stats["shared"]["valid_labels"],3)
        self.assertEqual(stats["shared"]["positive_labels"],2)
        self.assertEqual(state.history()["through_month"],first+10)

    def test_order_invalid_unavailable_and_atomic_retry(self):
        x=calendar_panel(month_index(1998,3))
        following=calendar_panel(x.month_index+1)
        state=CalendarBase()
        with self.assertRaises(ValueError):state.release(x,[])
        state.issue(x)
        with self.assertRaises(ValueError):state.issue(x)
        with self.assertRaises(ValueError):state.release(following,[])
        prior=state.history()
        y=[0]*len(x.stamps)
        with self.assertRaises(ValueError):state.release(x,y[:-1])
        y[-1]=2
        with self.assertRaises(ValueError):state.release(x,y)
        self.assertEqual(prior,state.history())
        state.release(x,iter([None]*len(x.stamps)))
        with self.assertRaises(ValueError):state.release(x,y)
        result=state.issue(following)
        self.assertTrue(np.all(result.cell72==.5) and np.all(result.seasonal==.5))
        self.assertEqual(state.accounting()["shared"]["count_additions"],0)


if __name__=="__main__":
    unittest.main()
