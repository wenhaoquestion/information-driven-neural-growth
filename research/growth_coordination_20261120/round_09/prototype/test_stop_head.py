"""Technical oracle for the route-local stopping clock and exact round-eight control."""
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations, product
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import unittest

import numpy as np


HERE = Path(__file__).resolve().parent
ROUND8 = HERE.parents[1] / "round_08/prototype"
sys.path.insert(0, str(ROUND8))
import pair_head as original
from stop_head import commission


OFFSETS = (-2, -1, 0, 1, 2)
RECEIPT = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sigmoid(x):
    return 1/(1+math.exp(-x))


def offset_prob(p, d):
    odds = p/(1-p)
    return odds * math.exp(d) / (1+odds*math.exp(d))


def same_parameters(a, b):
    for name in ("main", "pair_weights", "ids", "accumulator"):
        np.testing.assert_array_equal(getattr(a,name), getattr(b,name))


@dataclass
class Oracle:
    width: int
    allowed: tuple
    early: bool
    visits: int = 0
    index: int = 0
    age: int = 0
    roster: list = field(default_factory=list)
    evidence: list = field(default_factory=lambda: [1.]*5)
    beta: list = field(default_factory=list)
    accumulator: float = 1.
    counts: Counter = field(default_factory=Counter)
    events: list = field(default_factory=list)

    def __post_init__(self):
        self.beta = [0.]*(self.width+1)

    @property
    def stopped(self):
        return len(self.roster) >= min(4, len(self.allowed))

    def candidate(self):
        if self.stopped:
            return None
        pair = self.allowed[self.index]
        return None if pair in self.roster else pair

    def design(self, bits):
        signs = [2*int(v)-1 for v in bits]
        return [1]+signs+[signs[i]*signs[j] for i,j in self.roster]

    def adjustment(self, bits):
        return sum(x*b for x,b in zip(self.design(bits), self.beta, strict=True))

    def predict(self, base, bits):
        p = sigmoid(math.log(base/(1-base)) + self.adjustment(bits))
        pair = self.candidate()
        if pair is None:
            return p, None, []
        i,j = pair
        v = 1 if bits[i] == bits[j] else -1
        probs = [offset_prob(p, d*v) for d in OFFSETS]
        return p, sum(w*pr for w,pr in zip(self.evidence, probs))/sum(self.evidence), probs

    def update(self, global_step, bits, y, p, alternatives):
        design = self.design(bits)
        residual = y-p
        self.accumulator += residual**2
        delta = .2*residual / math.sqrt(self.accumulator)
        self.beta = [w+delta*x for w,x in zip(self.beta, design, strict=True)]
        self.visits += 1
        work = self.counts
        work["served"] += len(self.roster)
        if self.stopped:
            work["stopped"] += 1
            return
        self.age += 1
        pair = self.candidate()
        close = self.age == 64
        if pair is None:
            work["skipped"] += 1
            work["skip_starts"] += self.age == 1
        else:
            work["shadow"] += 1
            work["starts"] += self.age == 1
            for k,pr in enumerate(alternatives):
                self.evidence[k] *= pr/p if y else (1-pr)/(1-p)
            e4 = sum(self.evidence[k] for k in (0,1,3,4))/4
            e5 = sum(self.evidence)/5
            abandon = False
            if self.early and 8 <= self.age <= 63:
                work["checks"] += 1
                abandon = e4 <= 1/16
            close |= abandon
            if close:
                admit = self.age == 64 and e5 >= 10
                kind = "admitted" if admit else "abandoned" if abandon else "rejected"
                work[kind] += 1
                self.events.append(dict(step=global_step, start_route_visit=self.visits-self.age+1,
                                        route_visit=self.visits, pair=pair, age=self.age, status=kind,
                                        log_e4=math.log(e4), log_e5=math.log(e5)))
                if admit:
                    self.roster.append(pair)
                    self.beta.append(0.)
        if close:
            self.age = 0
            self.index = (self.index+1)%len(self.allowed)
            self.evidence = [1.]*5


def crossing_path(end, p):
    """Find an outcome sequence that first crosses 1/16 at exactly end for a constant parent."""
    probs = [offset_prob(p,d) for d in (-2,-1,1,2)]
    paths = {0: ()}
    for t in range(1,end+1):
        available = {}
        for k, path in paths.items():
            for y in (0,1):
                h = k+y
                value = sum((q/p)**h*((1-q)/(1-p))**(t-h) for q in probs)/4
                if t < 8 or (value <= 1/16) == (t == end):
                    available[h] = path+(y,)
        paths = available
    if not paths:
        raise AssertionError(f"fixture has no crossing at {end}")
    return next(iter(paths.values()))


class StopTests(unittest.TestCase):
    def test_disabled_matches_original(self):
        width, routes = 5, (4, 11)
        rng = random.Random(910071)
        warm = [(routes[t%2], .32 if t%3 else .62,
                 [rng.randrange(2) for _ in range(width)], rng.randrange(2)) for t in range(154)]
        models = [original.commission(width,routes,warm,"growing"), commission(width,routes,warm,"fixed64")]
        local = Counter()
        max_p = max_shadow = 0.
        closed = admitted = 0
        for t in range(1,1914):
            r = routes[(t//9)%2]
            k = local[r]
            x = [rng.randrange(2) for _ in range(width)]
            q = .42 if rng.randrange(2) else .66
            if r == 4:
                pair = list(combinations(range(width),2))[(k//64)%10]
                y = int(x[pair[0]] == x[pair[1]]) if k<4*64 else rng.randrange(2)
            else:
                y = int(x[0] == x[1]) if k<64 else rng.randrange(2)
            a,b = [h.forecast(r,q,x) for h in models]
            self.assertEqual(a[0],b[0])
            self.assertEqual(a[1].candidate_pair,b[1].candidate_pair)
            self.assertEqual(a[1].shadow_probability,b[1].shadow_probability)
            max_p = max(max_p,abs(a[0]-b[0]))
            if a[1].shadow_probability is not None:
                max_shadow = max(max_shadow,abs(a[1].shadow_probability-b[1].shadow_probability))
            for m,(_,ticket) in zip(models,(a,b),strict=True):
                m.update(r,q,x,y,ticket)
            local[r] += 1
            same_parameters(models[0].states[r],models[1].states[r])
            if models[0].states[r].evidence is not None:
                np.testing.assert_array_equal(models[0].states[r].evidence,models[1].states[r].evidence)
            else:
                self.assertIsNone(models[1].states[r].evidence)
            old, new = models[0].last_review, models[1].last_test
            if old and old["step"]==t:
                self.assertEqual((t,old["pair"],old["route_visit"],old["admitted"],old["log_lr"]),
                                 (new["step"],new["pair"],new["route_visit"],new["admitted"],new["log_e5"]))
                self.assertEqual(64,new["age"])
                closed += 1
                admitted += old["admitted"]
            else:
                self.assertFalse(new and new["step"]==t)
        a, b = [m.accounting() for m in models]
        excluded = {"mode"}
        shared = [k for k in a if k in b and k not in excluded]
        self.assertEqual(set(shared), set(a)-excluded)
        for k in shared:
            self.assertEqual(a[k],b[k],k)
        self.assertEqual(a["warm"],b["warm"])
        self.assertEqual(b["stop_checks"],0)
        self.assertGreaterEqual(admitted,4)
        self.assertGreater(a["skipped_resident_visits"],0)
        RECEIPT["disabled_stop_round_eight"] = dict(visits=sum(local.values()), forecast_error=max_p,
            shadow_error=max_shadow, exact_parameters_after_every_update=True, matched_old_counters=shared,
            closures=closed, admissions=admitted, skipped_resident_visits=a["skipped_resident_visits"])

    def test_analytic_boundaries(self):
        cases = []
        for end in (18, 63, 64):
            p = .4 if end == 63 else .5
            path = crossing_path(end,p)
            h = commission(3,[3],[],"early",allowed_pairs={3:[(0,1),(0,2)]})
            o = Oracle(3, ((0,1),(0,2)), True)
            for t,y in enumerate(path,1):
                x = (t%2,t%2,t%3==0)
                q = sigmoid(math.log(p/(1-p))-o.adjustment(x))
                obs,k = h.forecast(3,q,x)
                pred,_,comp = o.predict(q,x)
                self.assertAlmostEqual(obs,p,places=13)
                self.assertEqual((0,1),k.candidate_pair)
                h.update(3,q,x,y,k)
                o.update(t,x,y,pred,comp)
                self.assertEqual(bool(h.last_test),t==end)
            last = h.last_test
            self.assertEqual(last["status"],"abandoned" if end<64 else "rejected")
            self.assertEqual(last["age"],end)
            self.assertAlmostEqual(last["log_e4"],o.events[-1]["log_e4"],places=11)
            self.assertLessEqual(math.exp(last["log_e4"]),1/16)
            self.assertEqual(h.accounting()["stop_checks"],min(63,end)-7)
            _, nxt = h.forecast(3,.5,(1,0,1))
            self.assertEqual(nxt.candidate_pair,(0,2))
            cases.append(dict(age=end,status=last["status"],log_e4=last["log_e4"],
                              charged_checks=min(63,end)-7,next_pair=list(nxt.candidate_pair)))
        RECEIPT["first_crossing_paths"] = cases

    def test_filtered_clock_oracle(self):
        allowed = {2:((0,1),(0,3),(1,3)), 9:((1,2),), 15:()}
        local = {r:Oracle(4,ids,True) for r,ids in allowed.items()}
        model = commission(4,list(allowed),[],"early",allowed_pairs=allowed)
        frozen_replay = []
        rng = random.Random(91719)
        max_lr = max_p = max_shadow = 0.
        total = 1801
        for step in range(1,total+1):
            r = (2,9,2,15,2,9,2,15,2)[(step-1)%9]
            o = local[r]
            x = tuple(rng.randrange(2) for _ in range(4))
            # Keep a neutral parent even once features have trained; the oracle
            # computes this supplied base causally from strictly earlier labels.
            q = sigmoid(-o.adjustment(x))
            pair = o.candidate()
            if pair is None:
                y = rng.randrange(2)
            else:
                agrees = pair == allowed[r][0] or o.visits > 800
                parity = int(x[pair[0]]==x[pair[1]])
                y = parity if agrees or o.age%2==0 else 1-parity
            p,tk = model.forecast(r,q,x)
            expect,s,alts = o.predict(q,x)
            self.assertEqual(tk.candidate_pair,pair)
            self.assertAlmostEqual(p,expect,places=13)
            max_p = max(max_p,abs(p-expect))
            if s is None:
                self.assertIsNone(tk.shadow_probability)
            else:
                self.assertAlmostEqual(s,tk.shadow_probability,places=12)
                max_shadow=max(max_shadow,abs(s-tk.shadow_probability))
            model.update(r,q,x,y,tk)
            o.update(step,x,y,expect,alts)
            event = o.events[-1] if o.events and o.events[-1]["step"]==step else None
            real = model.last_test if model.last_test and model.last_test["step"]==step else None
            self.assertEqual(bool(real),bool(event))
            if real:
                for k in ("step","pair","age","route_visit","start_route_visit","status"):
                    self.assertEqual(real[k],event[k],k)
                for k in ("log_e4","log_e5"):
                    max_lr=max(max_lr,abs(real[k]-event[k]))
                    self.assertAlmostEqual(real[k],event[k],places=11)
                self.assertAlmostEqual(math.log((1+4*math.exp(real["log_e4"]))/5),real["log_e5"],places=11)
            frozen_replay.append((r,q,x,y,p,tk.shadow_probability,status_key(real)))
        report = model.accounting()
        w=sum((o.counts for o in local.values()),Counter())
        for key,n in (("stop_checks",w["checks"]),("abandoned",w["abandoned"]),
                      ("closed_tests",w["abandoned"]+w["admitted"]+w["rejected"]),
                      ("served_pair_products",w["served"]),("shadow_pair_products",w["shadow"]),
                      ("shadow_evidence_updates",5*w["shadow"]),("skipped_resident_visits",w["skipped"]),
                      ("admissions",w["admitted"])):
            self.assertEqual(report[key],n,key)
        self.assertEqual(w["skipped"], 64*w["skip_starts"])
        self.assertGreater(w["skipped"],0)
        self.assertGreater(w["abandoned"],0)
        self.assertEqual(len(model.states[9].ids),1)
        self.assertEqual(len(model.states[15].ids),0)
        self.assertEqual(report["eligible_pair_counts"],{"2":3,"9":1,"15":0})
        second = commission(4,list(allowed),[],"early",allowed_pairs=allowed)
        for r,q,x,y,p,s,e in frozen_replay:
            p2,k = second.forecast(r,q,x)
            self.assertEqual((p2,k.shadow_probability),(p,s))
            second.update(r,q,x,y,k)
            event = second.last_test
            self.assertEqual(status_key(event) if event and event["step"]==k.step+1 else None,e)
        self.assertEqual(second.accounting(), report)
        RECEIPT["independent_filtered_route_oracle"] = dict(visits=total,counts=dict(w),route_counts={str(r):o.visits for r,o in local.items()},
             largest_observed_evidence_error=max_lr,largest_served_error=max_p,largest_shadow_error=max_shadow,
             identical_replay=True,eligible_pair_counts=report["eligible_pair_counts"])

    def test_admission_tangent_and_repeated_forecasts(self):
        head = commission(3,[0],[],"early",allowed_pairs={0:[(0,1)]})
        parent = original.commission(3,[0],[],"linear")
        rng = random.Random(917722)
        for t in range(1,65):
            bits = tuple(rng.randrange(2) for _ in range(3))
            y = int(bits[0]==bits[1])
            p,ticket = head.forecast(0,.46,bits)
            q,pt = parent.forecast(0,.46,bits)
            self.assertEqual(p,q)
            head.update(0,.46,bits,y,ticket)
            parent.update(0,.46,bits,y,pt)
            self.assertEqual(len(head.states[0].ids), int(t==64))
        self.assertEqual(head.last_test["status"],"admitted")
        self.assertEqual(head.states[0].pair_weights[0],0.)
        self.assertEqual(head.accounting()["stop_checks"],56)
        subset = []
        for bits in product(range(2),repeat=3):
            for base in (.2,.5,.8):
                a,t = head.forecast(0,base,bits)
                b,s = parent.forecast(0,base,bits)
                self.assertEqual((a,t.eta),(b,s.eta))
                subset.append((bits,base))
        x,base = subset[0]
        p,t = head.forecast(0,base,x)
        p2,old=head.forecast(0,base,x)
        self.assertEqual(p,p2)
        with self.assertRaises(ValueError):
            head.update(0,base,x,3,t)
        head.update(0,base,x,1,t)
        with self.assertRaises(ValueError):
            head.update(0,base,x,1,old)
        q,s = parent.forecast(0,base,x)
        parent.update(0,base,x,1,s)
        np.testing.assert_array_equal(head.states[0].main,parent.states[0].main)
        coef = head.states[0].pair_weights[0]
        self.assertGreater(coef,0.)
        err=0.
        for bits,base in subset:
            _,a=head.forecast(0,base,bits)
            _,b=parent.forecast(0,base,bits)
            err=max(err,abs(a.eta-b.eta - coef*(1 if bits[0]==bits[1] else -1)))
        self.assertLess(err,1e-13)
        RECEIPT["admission_boundary"]=dict(first_forecasts_equal=len(subset),closing_step=64,
            first_learned_coefficient=float(coef),next_logit_maximum_error=err)

    def test_partial_and_inert_dictionary(self):
        for mode in ("fixed64","early"):
            h = commission(3,[5,9],[],mode,allowed_pairs={5:[(0,2),(1,2)],9:[]})
            for i in range(7):
                x=(i%2,i%3==1,i%5==2)
                for r in (5,9):
                    p,t=h.forecast(r,.5,x)
                    h.update(r,.5,x,i%2,t)
            self.assertEqual(h.window(5)["age"],7)
            self.assertEqual(h.window(5)["kind"],"probe")
            self.assertEqual(h.window(9)["kind"],"stopped")
            self.assertIsNone(h.window(9)["candidate_pair"])
            self.assertEqual(h.accounting()["stop_checks"],0)
            self.assertEqual(h.accounting()["shadow_evidence_updates"],35)
            self.assertIsNone(h.last_test)
        RECEIPT["partial_window"]=dict(open_age=7,early_checks=0,evidence_additions=35,empty_route_pairs=0)


def status_key(event):
    return None if event is None else (event["route"],tuple(event["pair"]),event["status"],event["age"],
                                       event["log_e4"],event["log_e5"])


if __name__ == "__main__":
    save = "--receipt" in sys.argv
    if save:
        sys.argv.remove("--receipt")
    result=unittest.main(exit=False).result
    if save and result.wasSuccessful():
        files=[Path(__file__).resolve(),HERE/"stop_head.py",ROUND8/"pair_head.py"]
        doc={"status":"PASS","tests":result.testsRun,"fixtures":"Nonregistered technical fixtures only.",
             "checks":RECEIPT,"sha256":{p.name:sha(p) for p in files}}
        (HERE/"verification.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    sys.exit(int(not result.wasSuccessful()))
