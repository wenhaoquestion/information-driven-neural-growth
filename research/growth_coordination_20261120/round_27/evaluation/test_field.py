"""Check the physical schema, prior menu identity and feasible forecast costs on synthetic issues."""
import math
import unittest
import numpy as np
from field_io import sig
from field_worker import ARMS,EPS,OUTPUT,PRICE,cert
from transform import issue_arm

class TestPublicAllocation(unittest.TestCase):
    def test_schema_and_menu(self):
        self.assertEqual(len(OUTPUT),20)
        for proposal in (np.full(20,.5), np.asarray([.78,.22]*10), np.asarray([.995]+[.525]*19)):
            q=np.full(20,.5);bank=np.tile([.3,.2,.2,.3],(20,1));index=('delayed',24)
            keys=[('permanent','delayed','scored','24','2019-01','start','stamp','1')]*20
            outputs={a:PRICE[a](q,proposal,joint=bank) for a in ARMS}
            m=outputs['menu'];pick=m.menu_choice
            r26=issue_arm(pick,q,proposal,joint=bank)
            np.testing.assert_array_equal(r26.probabilities,m.probabilities)
            np.testing.assert_array_equal(r26.a_probabilities,m.a_probabilities)
            for a,r in outputs.items():
                record=cert(a,r,pick,index,keys,q,proposal)
                costs=np.maximum(np.log(q/r.a_probabilities),np.log((1-q)/(1-r.a_probabilities)))
                self.assertLessEqual(math.fsum(sorted(costs,reverse=True)[:2]),2*EPS+1e-13)
                self.assertEqual(record['sha256'],sig(r.probabilities,r.a_probabilities));self.assertEqual(record['K'],2)
                np.testing.assert_array_equal(r.probabilities[q==proposal],bank[q==proposal])
            self.assertLessEqual(outputs['allocator'].objective,m.objective+1e-8)

if __name__=='__main__':unittest.main()
