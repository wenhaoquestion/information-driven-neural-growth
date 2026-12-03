"""Independent tiny state and schedule enumerations, using no real labels."""
import hashlib
import itertools
import math
import unittest

import numpy as np

import outcomes as out


class OutcomesTest(unittest.TestCase):
    def test_feedback_marginalization_and_missing(self):
        p=np.tile([.4,.3,.1,.2],(5,1));y=np.asarray([[1,0],[1,-1],[-1,0],[0,1],[-1,-1]])
        self.assertTrue(np.allclose(out.coarse(p,y),[-math.log(x) for x in (.3,.5,.7,.1,1.)]))
        mask=out.coarse_stats(out.coarse(p,y),y,y)
        self.assertEqual(mask["any_feedback_hours"],4)
        self.assertEqual(mask["by_feedback"]["neither"]["loss_nats"],0.)
        self.assertEqual(mask["by_feedback"]["both"]["hours"],2)
        np.testing.assert_allclose(out.coarse(p,y)[[0,3]],out.core.loss_vectors(p)["joint"][[0,3],[1,2]])

    def test_source_mask_and_unknown(self):
        native=np.asarray([[1,-1],[-1,0],[1,1],[0,0]])
        visible=np.asarray([[False,True],[False,True],[True,False],[True,True]])
        fb=np.where(visible,native,-1);zeros=np.asarray([[0,0],[0,1],[0,0],[1,0]],dtype=bool)
        q=out.availability(native,fb,visible,zeros);n=q["by_direction"]["northbound"]
        self.assertEqual([n[k] for k in ("naturally_unknown","withheld_known","suppressed_already_unknown","recorded_zero")],[1,1,1,1])
        self.assertEqual(q["cross"]["north_only"]["neither"],1)
        for day in ("2026-01-01","2026-03-07","2026-08-31"):
            byte=hashlib.sha256(("R20-public-outage|"+day).encode()).digest()[0]
            self.assertEqual(out.exposed(day),((True,True) if byte<64 else (True,False) if byte<160 else (False,True)))

    def test_common_assessment_and_cross_scenario_objectives(self):
        # Unobserved pair may be any of four states. The two choices on this hour share the same physical outcome.
        y=np.array([[-1,-1],[1,-1],[1,0],[0,1]])
        p=np.tile([.3,.4,.1,.2],(4,1));q=np.tile([.2,.15,.45,.2],(4,1))
        probs={"masked":{a:p for a in out.ARMS},"natural":{a:q for a in out.ARMS}}
        sel={"masked":{(d,a):np.array([0,1,2,2]) for d in out.DESIGNS for a in out.ARMS},
             "natural":{(d,a):np.array([1,0,2,2]) for d in out.DESIGNS for a in out.ARMS}}
        fb={"natural":y,"masked":np.array([[-1,-1],[-1,-1],[1,-1],[-1,1]])}
        v=out.cross(y,fb,probs,sel)["arms"]["obs"]
        labels=[(0,0),(1,0),(0,1),(1,1)]
        legal=[[i for i,z in enumerate(labels) if all(a<0 or a==b for a,b in zip(row,z))] for row in y]
        def loss(prob,z,name):
            a,b=labels[z]
            if name=="joint":return -math.log(prob[z])
            if name=="conditional":return -math.log(prob[z]/(prob[1]+prob[2])) if z in (1,2) else 0.
            return -.5*(math.log(sum(prob[i] for i,k in enumerate(labels) if k[0]==a))+math.log(sum(prob[i] for i,k in enumerate(labels) if k[1]==b)))
        for name in out.LOSSES:
            all_values=[sum(loss(p[i],z,name)-loss(q[i],z,name) for i,z in enumerate(zs)) for zs in itertools.product(*legal)]
            rec=v["loss"][name]
            self.assertAlmostEqual(rec["lower_nats"],min(all_values));self.assertAlmostEqual(rec["upper_nats"],max(all_values))
        for d in out.DESIGNS:
            def hit(i,z,pick):
                a,b=labels[z]
                return int(i<2 and labels[z][pick]==1 and (d=="marginal" or a+b==1))
            vals=[sum(hit(i,z,i%2)-hit(i,z,1-i%2) for i,z in enumerate(zs)) for zs in itertools.product(*legal)]
            self.assertEqual((v["schedules"][d]["lower"],v["schedules"][d]["upper"]),(min(vals),max(vals)))
        self.assertLess(v["schedules"]["exclusive"]["lower"],0);self.assertGreater(v["schedules"]["exclusive"]["upper"],0)
        for s in out.SCENARIOS:
            common=out.core.total(out.coarse(p,fb[s])-out.coarse(q,fb[s]))
            self.assertAlmostEqual(v["common_coarsened_loss"][s]["loss_nats"],common)
        self.assertNotAlmostEqual(v["own_different_masks_delta_nats"],v["common_coarsened_loss"]["natural"]["loss_nats"])

    def test_six_unambiguous_witnesses(self):
        y=np.array([[-1,0],[1,1]]);m=np.array(["2026-01"]*2);t=("x","y")
        p=np.tile([.4,.3,.1,.2],(2,1));q=np.tile([.4,.1,.3,.2],(2,1))
        prob={a:p if a=="obs" else q for a in out.ARMS}
        sel={(d,a):np.array([0 if a=="obs" else 1,2]) for d in out.DESIGNS for a in out.ARMS}
        w={v["quantity"]:v for v in out.witnesses("masked","delayed",m,t,y,prob,sel)}
        self.assertEqual(len(w),6);self.assertEqual(w["schedule_exclusive"]["max_delta"],1)
        self.assertEqual(w["schedule_exclusive"]["min_delta"],0)
        self.assertNotEqual(w["loss_marginal"]["min_delta"],w["schedule_marginal"]["min_delta"])
        self.assertEqual(set(w["loss_joint"]["feasible_states"].split("|")),{"00","10"})


if __name__=="__main__":unittest.main()
