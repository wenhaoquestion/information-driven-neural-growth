"""Small deterministic fixtures for pair admission, delayed numerical use, and costs."""
from datetime import datetime, timedelta
from pathlib import Path
import math
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
from pair_head import MODES, commission
from account import GrowthAccount, WarmScreenAccount, loss


def exercise(n, routes=(0,)):
    j=4
    models={a:commission(j,routes,[],a) for a in MODES}
    audit=GrowthAccount(j=j)
    rng=random.Random(342221)
    for t in range(n):
        stamp=datetime(2000,1,30)+timedelta(hours=t)
        r=routes[t%len(routes)]
        x=tuple(rng.randrange(2) for _ in range(j))
        y=int(x[0]==x[1])
        p={}
        eta={}
        ticket={}
        g=models["growing"]
        state=g.states[r]
        frame=dict(served=state.ids.copy(),coefficients=state.pair_weights.copy())
        for a,m in models.items():
            p[a],ticket[a]=m.forecast(r,.5,x)
            eta[a]=ticket[a].eta
        frame["main_eta"]=float(math.log(.5)-math.log1p(-.5)+state.main[0]+state.main[1:] @ ticket["growing"].signs)
        for a,m in models.items():
            m.update(r,.5,x,y,ticket[a])
        closing=g.last_review if g.last_review is not None and g.last_review["step"]==t+1 else {}
        decision=g.last_event if g.last_event is not None and g.last_event["step"]==t+1 else {}
        frame.update(eta=eta["growing"],probe=ticket["growing"].candidate_pair,review=bool(closing),
                     log_bf=closing.get("log_lr"),admission=decision.get("pair"),
                     after_ids=state.ids,after_coefficients=state.pair_weights)
        audit.observe(stamp,y,r,state.visits,x,p,frame,eta)
    return audit.finish(reported_work={a:m.accounting() for a,m in models.items()})


class TestAccounting(unittest.TestCase):
    def test_cold_pair_function_preservation_and_real_updates(self):
        result=exercise(139)
        event=result["admissions"][0]
        self.assertEqual((event["local_visit"],event["pair"],event["inserted_coefficient"]),(64,[0,1],0))
        self.assertEqual(event["first_served_forecast"]["local_visit"],65)
        self.assertEqual(event["first_training_update"]["local_visit"],65)
        self.assertEqual(event["first_exact_ablation_effect"]["local_visit"],66)
        self.assertEqual(event["first_ablation_effect_over_1e_12"]["local_visit"],66)
        self.assertEqual(event["served_forecasts_after_admission"],75)
        self.assertEqual(result["first_growth_vs_main_divergence"]["first_exact_probability_divergence"]["local_visit"],66)
        self.assertLess(result["max_abs_review_log_bf_error"],1e-12)
        self.assertEqual(result["routes"]["0"]["incomplete_probe_visits"],11)
        self.assertEqual(result["deployment"]["work"]["shadow_evidence_updates"],5*139)
        self.assertEqual(len(result["monthly"]),2)
        self.assertIn("full",result["deployment"]["contrasts"])

    def test_censoring_and_per_route_clocks(self):
        joined=exercise(128,routes=(0,1))
        self.assertEqual(len(joined["reviews"]),2)
        for e in joined["admissions"]:
            self.assertEqual(e["local_visit"],64)
            self.assertEqual(e["served_forecasts_after_admission"],0)
            self.assertIsNone(e["first_exact_ablation_effect"])
        self.assertNotIn("first_exact_probability_divergence",joined["first_growth_vs_main_divergence"])

    def test_scoring_saturation_and_partial_work(self):
        acc=GrowthAccount(j=2)
        common=dict(served=[],coefficients=[],eta=800.,probe=(0,1),review=False,log_bf=None,
                    admission=None,after_ids=[],after_coefficients=[])
        ledger=acc.observe("2000-01-01",0,0,1,(0,1),{"grow":1.,"main":1.},common,{"grow":800.,"main":800.})
        out=acc.finish()
        self.assertEqual(ledger["eta_grow"],800.)
        self.assertEqual(out["deployment"]["loss_nats"]["grow"],800.)
        self.assertEqual(out["deployment"]["rounded_to_one"]["main"],1)
        self.assertEqual(loss(-800,1),800.)
        self.assertEqual(out["routes"]["0"]["incomplete_probe_visits"],1)

    def test_warm_logical_work_and_order_fingerprint(self):
        w=WarmScreenAccount(45)
        w.observe("2000-01-01",2,.5,1,0)
        w.observe("2000-01-02",4,.5,0,0)
        out=w.finish()
        self.assertEqual(out["logical_pair_cases"],1980)
        self.assertEqual(out["logical_offset_evidence_updates"],9900)
        self.assertEqual(out["per_route"]["2"]["residual_sum"],.5)
        self.assertNotEqual(out["per_route"]["4"]["residual_sum"],.5)
        swapped=WarmScreenAccount(45)
        swapped.observe("2000-01-02",4,.5,0,0)
        swapped.observe("2000-01-01",2,.5,1,0)
        self.assertNotEqual(out["residual_ledger_sha256"],swapped.finish()["residual_ledger_sha256"])


if __name__=="__main__":
    unittest.main()
