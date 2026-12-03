"""Field-specific fixture for the fresh calendar binding and protected-issue interchange."""
import unittest
from pathlib import Path
import numpy as np
from native_worker import native,SITE
from field_transform import ARMS,MODES,KEYS,OUTPUT,issue_arm,certificate,sig

class FieldTest(unittest.TestCase):
    def test_fresh_calendar(self):
        grid=native.Grid(SITE)
        self.assertEqual((grid.warm,grid.scored),(17516,17540))
        self.assertTrue(grid.stamps[0][0].startswith('2017-01-01T00:00'))
        self.assertTrue(grid.stamps[47][-1].startswith('2020-12-31T23:00'))
        self.assertTrue(all(set(map(tuple,b.bits)).issubset(set(map(tuple,native.DOMAIN))) for b in grid.blocks))

    def test_flat_and_mixed_payloads(self):
        q=np.array([.02,.96,.3,.8,.8,.02,.5,.5,.5,.5,.5,.5,.5,.5,.5,.5,.5,.5,.5,.5]);g=q.copy();g[2:4]=[.95,.01]
        joint=np.column_stack(((1-q)*.7,q*.4,(1-q)*.3,q*.6));keys=[('permanent','delayed','scored','24','2019-01','x','t','1')]*len(q)
        self.assertEqual(len(OUTPUT),len(KEYS)+7*len(ARMS))
        for a in ARMS:
            obj=issue_arm(MODES[a],q,g,joint=joint);rec=certificate(a,obj,'delayed',24,keys,q,g)
            self.assertEqual(rec['K'],2);self.assertEqual(rec['equal'],18);self.assertEqual(rec['sha256'],sig(obj.probabilities,obj.a_probabilities))
            np.testing.assert_array_equal(obj.probabilities[q==g],joint[q==g]);self.assertLessEqual(rec['projected_maximum_budget_residual'],1e-14)
            arr=issue_arm(MODES[a],q,q,joint=joint);np.testing.assert_array_equal(arr.a_probabilities,q);np.testing.assert_array_equal(arr.probabilities,joint)

if __name__=='__main__':unittest.main()
