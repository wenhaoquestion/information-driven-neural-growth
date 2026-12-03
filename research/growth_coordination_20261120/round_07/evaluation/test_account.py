"""Fixtures exercise the real 45-feature clock and a one-route synthetic ledger."""
import unittest
from account import POLICIES, StudyAccount, calendar_slot


class TestAccounting(unittest.TestCase):
    def test_real_clock_boundaries(self):
        for t,d,s in [(1,0,0),(64,0,0),(65,1,1),(2880,44,44),(2881,0,0),
                      (5760,44,44),(5761,0,None),(8640,44,None),(11520,44,None),
                      (11521,0,0),(14400,44,44),(14401,0,None)]:
            for schedule, expected in (("square",s),("dense",d)):
                self.assertEqual(calendar_slot(t,45,64,schedule)[0],expected)

    def test_summary_prefix_bookkeeping_partial_and_reacquisition(self):
        # 4 features x two visits. First two sweeps coincide through visit 16.
        # Initial ID 0 returns after eviction; append-once stops after its first admission.
        acc=StudyAccount(j=4,block=2)
        current={a:[0,1,2] for a in POLICIES}
        for t in range(1,18):
            suffix="01" if t<10 else "02"
            frames={}
            for a in POLICIES:
                mode,kind=a.split("_")
                # Explicit fixture timeline independent of the calendar helper.
                slot=((t-1)//2)%4 if t<=16 or mode=="dense" else None
                residents=current[a].copy()
                stopped=kind=="append" and len(residents)==4
                candidate=None if stopped or slot in residents else slot
                review=candidate is not None and t%2==0
                took=review and t in (8,10)
                outgoing=residents[0] if took and kind!="append" else None
                frames[a]=dict(p=.4 if t%2 else .7,served=residents,scheduled=None if stopped else slot,
                               probe=candidate,review=review,admission=candidate if took else None,eviction=outgoing)
                if took:
                    if kind=="append":
                        current[a].append(candidate)
                    else:
                        current[a][0]=candidate
            ledger=acc.observe(f"2000-{suffix}-01T00:{t:02d}:00",t%2,0,t,frames)
        self.assertEqual(ledger["square_share_probe"],"")
        result=acc.finish()
        self.assertEqual(result["deployment"]["exact_dense_square_shared_prefix_rows"]["share"],16)
        self.assertEqual(result["work"]["dense_append"]["stopped_search_visits"],9)
        self.assertEqual(result["work"]["dense_share"]["warm_feature_readmissions"],1)
        self.assertEqual(result["work"]["dense_share"]["proposal_forecasts"],6)
        self.assertEqual(result["work"]["square_share"]["proposal_forecasts"],6)
        returned=next(x for x in result["admissions"] if x["arm"]=="dense_share" and x["incoming"]==0)
        self.assertTrue(returned["first_explicit_admission"])
        self.assertTrue(returned["returning_warm_feature"])
        self.assertEqual(returned["local_visits_since_eviction_or_deployment"],2)
        self.assertEqual(returned["complete_reviews_since_absence"],1)
        self.assertEqual(result["monthly"]["2000-01"]["n"],9)
        self.assertIsNone(result["contrasts"]["share"]["nats_per_avoided_probe_pair"])
        self.assertIsNone(result["monthly"]["2000-01"]["contrasts"]["share"]["nats_per_avoided_probe_pair"])

    def test_identical_prefix_and_model_counter_validation(self):
        arms=("dense_share","square_share")
        acc=StudyAccount(arms)
        f=dict(p=.41,served=[0,2,5],scheduled=0,probe=None,review=False,admission=None,eviction=None)
        with self.assertRaisesRegex(ValueError,"shared clock prefix"):
            acc.observe("2000-01-01",1,3,1,{arms[0]:f,arms[1]:dict(f,p=.42)})
        acc=StudyAccount(arms)
        acc.observe("2000-01-01",1,3,1,{a:f for a in arms})
        with self.assertRaisesRegex(ValueError,"proposal_forecasts"):
            acc.finish({a:{"proposal_forecasts":1} for a in arms})

    def test_partial_open_probe_on_short_route(self):
        a=StudyAccount(("square_share",))
        f=dict(p=.41,served=[1,2,5],scheduled=0,probe=0,review=False,admission=None,eviction=None)
        a.observe("2000-01-01",0,3,1,{"square_share":f})
        counts=a.finish()["work"]["square_share"]
        self.assertEqual((counts["probe_windows_started"],counts["proposal_forecasts"],counts["proposal_reviews"]),(1,1,0))


if __name__=="__main__":
    unittest.main()
