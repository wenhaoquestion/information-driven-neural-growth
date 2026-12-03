"""Invented panels check six standalone products and warm/terminal charges."""
import unittest

import numpy as np

import base_costs
from calendar_base import CalendarBase, calendar_panel, month_index


class StandaloneBases(unittest.TestCase):
    def test_independent_outputs_and_costs(self):
        rows={}
        panels=[calendar_panel(month_index(2002,1)+i) for i in range(6)]
        y=[np.where(np.arange(len(p.stamps))%7==0,-1,(p.cells+i)%2).astype(np.int8)
           for i,p in enumerate(panels)]
        for clock,delay in base_costs.CLOCKS.items():
            joint=CalendarBase()
            clock_rows=[]
            for i,p in enumerate(panels):
                if i>=delay:
                    joint.release(panels[i-delay],y[i-delay])
                q=joint.issue(p)
                clock_rows.append(base_costs.Block(i,p.month_index,"warm" if i<3 else "scored",p.cells,y[i],
                    dict(base=q.seasonal,quarter=q.quarter,cell144=q.cell144)))
            rows[clock]=clock_rows
        result=base_costs.run(rows)
        for clock,delay in base_costs.CLOCKS.items():
            for a,resource in result[clock].items():
                w=resource["work"]
                self.assertEqual(w["terminal"]["releases"],delay)
                self.assertEqual(w["scored"]["releases"],3-delay)
                self.assertEqual(w["warm"]["releases"],3)
                self.assertEqual(w["scored"]["issued_rows"],sum(map(len,y[3:])))
                self.assertEqual(w["after_terminal_retained_numeric_bytes"],dict(base=29952,quarter=11520,cell144=2304)[a])
                self.assertEqual(w["before_terminal_retained_numeric_bytes"]-w["state_count_array_bytes"],
                                 sum(map(len,y[-delay:])))
                self.assertGreater(resource["median_warm_s"],0)
                self.assertEqual(len(resource["timing_pass_ns"]),3)


if __name__=="__main__":
    unittest.main()
