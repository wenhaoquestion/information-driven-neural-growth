"""Synthetic checks of retrospective shadow, pipeline and service attribution."""
from contextlib import ExitStack
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mechanism as m


def review_fixture(outcomes,reason,terminal=False,arm="fit8"):
    physical=[None,(0,23)]
    offsets=np.zeros((1,144));phys=m.offsets([None,(0,23,1.)])
    old=(1,.25);new=(1,.75)
    origin=4;data={};issues={};stages={};closed={}
    def add(t,y):
        n=24;labels=np.full(n,y,dtype=np.int8)
        b=m.Block(str(t),["2010-01-04T12:00:00+00:00"]*n,["northbound"]*n,np.full(n,72),labels,
                  {"base":np.full(n,.5)}, {},{},offsets,phys)
        data[t]=b
        b.p[arm]=b.probabilities(0,old);b.shadow_inc[arm]=b.p[arm].copy();b.shadow[arm]=b.probabilities(0,new).copy()
        return b
    hist=add(1,1)
    ids=list(range(origin,origin+len(outcomes)))
    total=0.;valid=0;used=0
    for i,(t,y) in enumerate(zip(ids,outcomes,strict=True),1):
        b=add(t,y);s=m.nats(b.shadow_inc[arm],b.y);n=m.nats(b.shadow[arm],b.y)
        common=dict(incumbent_id=1,incumbent_coef=.25,nominee_id=1,nominee_coef=.75)
        info=dict(**common,pending_review_block=origin,review_origin=origin,shadow_id=1,shadow_coef=.75,shadow_index=i)
        if i==1:
            a=m.nats(hist.p[arm],hist.y);c=m.nats(hist.shadow[arm],hist.y)
            info["ranking"]=dict(incumbent_id=1,incumbent_coef=.25,winner_id=1,winner_coef=.75,incumbent_loss=a,winner_loss=c,
                                 strict=True,history_block_ids=[1],history_valid_rows=24)
        issues[t]=dict(arms={arm:info})
        # Only one panel is used when the first crosses; the overlap is always issued before that decision.
        discard=bool(i>1 and reason in ("upper","lower") and not terminal)
        if not discard:total+=s-n;valid+=int((b.y>=0).sum());used+=1
        stage=dict(**common,origin=origin,block_id=t,shadow_index=i,used=not discard,discarded=discard,
                  incumbent_loss=None if discard else s,challenger_loss=None if discard else n,gain=None if discard else s-n,
                  cumulative_gain=None if discard else total,cumulative_valid=None if discard else valid,panels_used=None if discard else used)
        rec=dict(kind="terminal" if terminal else "issue",due=t,block=t if terminal else t+2,month=str(t+2))
        stages[t]=(rec,stage)
    chosen=ids[used-1];rec=stages[chosen][0]
    qual=reason=="upper";installed=qual and not terminal
    r=dict(**common,origin=origin,block_id=chosen,issued_issue_ids=ids,discarded_issue_ids=ids[used:],panels_used=used,
           cumulative_valid=valid,cumulative_gain=total,shadow_issues=len(ids),threshold=math.log(10),reason=reason,
           qualified=qual,installed=installed,effective_issue_id=rec["block"] if installed else None,terminal=terminal,
           action="refit" if installed else None)
    if installed:add(rec["block"],1)
    closed[origin]=(rec,r)
    return m.decision_rows("delayed",arm,origin,issues,{origin:ids},stages,closed,data,0,physical)


class MechanismTest(unittest.TestCase):
    def test_refit_and_discarded_overlap(self):
        r,stages=review_fixture([1,0],"upper")
        self.assertTrue(r["installed"])
        self.assertEqual(r["proposed_action"],"refit")
        self.assertLess(stages[1]["original_gain_nats"],0)
        self.assertIsNone(stages[1]["cumulative_used_gain_nats"])
        self.assertEqual(r["stages_discarded"],1)
        self.assertAlmostEqual(r["validation_gain_nats"],stages[0]["original_gain_nats"])

    def test_lower_timeout_and_censors(self):
        lower,unused=review_fixture([0,1],"lower")
        self.assertFalse(lower["installed"])
        self.assertEqual(unused[1]["status"],"discarded_after_lower")
        for outcomes,reason,terminal,arm in [([-1],"horizon",False,"fit1"),([-1]*8,"horizon",False,"fit8"),
                                              ([-1,-1],"terminal_censored",True,"fit8"),([-1,1],"upper",True,"fit8")]:
            r,stages=review_fixture(outcomes,reason,terminal,arm)
            self.assertFalse(r["installed"]);self.assertIsNone(r["effective_block"])
            self.assertEqual(r["stages_used"],len(outcomes))
            self.assertEqual(r["qualified"],reason=="upper")

    def test_original_native_panels_and_idempotence(self):
        import run
        rng=np.random.default_rng(12743);calendar=[];ys=[]
        for t in range(15):
            b=run.calendar_panel(run.FIRST+t)
            indices=np.arange(0,len(b.cells),16)
            indices=np.column_stack([indices,indices+1]).ravel()
            b=replace(b,stamps=tuple(b.stamps[i] for i in indices),directions=tuple(b.directions[i] for i in indices),
                    cells=b.cells[indices],bits=b.bits[indices]);calendar.append(b)
            signal=b.bits[:,5]^b.bits[:,24]^(b.bits[:,26] if t%6<3 else b.bits[:,25])
            y=(rng.random(len(signal))<(.1+.8*signal)).astype(np.int8);ys.append(y)
        ys[7][:]=-1
        with TemporaryDirectory() as tmp,patch.object(run,"WARM",5):
            p=Path(tmp)
            with ExitStack() as stack:
                ledger=run.Ledgers(stack,p)
                for clock in run.CLOCKS:
                    run.replay(clock,calendar,ys,[2*b.bits-1 for b in calendar],run.MODES,ledger)
            (p/"domain.json").write_text(json.dumps(dict(entries=run.ENTRIES,physical_terms=run.PHYSICAL_TERMS)))
            report=m.run(p)
            self.assertEqual(m.run(p),report)
            self.assertGreater(report["stage_rows"],0)
            for ck,summary in report["clocks"].items():
                self.assertAlmostEqual(summary["observed_fitted8_minus_coarse8_nats"],summary["telescope_fitted8_minus_coarse8_nats"])
                self.assertEqual(summary["arms"]["fixed_fit"]["state_runs"],1)


if __name__=="__main__":
    unittest.main()
