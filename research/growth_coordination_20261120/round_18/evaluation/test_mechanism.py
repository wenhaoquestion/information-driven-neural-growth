"""Synthetic warm-start and empty-start service paths, including overlapping and terminal shadows."""
from contextlib import ExitStack
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mechanism as m


def fixture(delay):
    terms=[None,(0,23)]
    aoff=np.zeros((1,144));phys=m.offsets([None,(0,23,1.)])
    warm=(1,.25);edit=(1,.75);last=(1,-.8);start=4;end=12
    blocks={};issues={};terminals={}
    for t in range(start-2,end):
        y=np.full(24,1 if t<=start else 0,dtype=np.int8)
        probs={a:np.full(24,.5) for a in (*m.HEADS,*m.MIXED)}
        b=m.Block(str(t),["2010-01-04T12:00:00+00:00"]*24,["northbound"]*24,np.full(24,72),y,probs,{},{},aoff,phys)
        blocks[t]=b
        if t<start:continue
        arms={}
        for arm in m.HEADS:
            st=warm if arm=="reference" or (arm=="proposal" and t<start+delay) else edit if arm=="proposal" else m.EMPTY
            arms[arm]=dict(anchor_id=0,incumbent_id=st[0],incumbent_coef=st[1],nominee_id=None,nominee_coef=None,
                           shadow_id=None,shadow_coef=None,shadow_index=None,review_origin=None,pending_review_block=None,ranking=None)
            probs[arm]=b.probabilities(0,st).copy()
        issues[t]=dict(kind="issue",block=t,due=t-delay,month=b.month,arms=arms,release={},
                       pending_origins=list(range(t-delay+1,t+1)))
    for t in range(end-delay,end):terminals[t]=dict(kind="terminal",due=t,block=t,month=blocks[t].month,release={})
    def review(origin,old,new,history):
        opened=issues[origin]["arms"]["proposal"]
        ht=m.effect(blocks,history,0,old,new);assert ht["gain_nats"]>0
        opened.update(nominee_id=new[0],nominee_coef=new[1],ranking=dict(strict=True,winner_id=new[0],winner_coef=new[1],
            incumbent_id=old[0],incumbent_coef=old[1],history_block_ids=history,incumbent_loss=ht["old_nats"],
            winner_loss=ht["new_nats"],history_valid_rows=ht["settled"]))
        issued=list(range(origin,min(end,origin+delay)))
        for i,t in enumerate(issued,1):
            b=blocks[t]
            issue=issues[t]["arms"]["proposal"]
            issue.update(review_origin=origin,shadow_index=i,pending_review_block=origin,shadow_id=new[0],shadow_coef=new[1])
            b.shadow_inc["proposal"]=b.p["proposal"].copy();b.shadow["proposal"]=b.probabilities(0,new).copy()
            s=m.nats(b.shadow_inc["proposal"],b.y);n=m.nats(b.shadow["proposal"],b.y)
            rec=issues[t+delay] if t+delay<end else terminals[t]
            common=dict(origin=origin,block_id=t,incumbent_id=old[0],incumbent_coef=old[1],nominee_id=new[0],nominee_coef=new[1])
            used=i==1;closing=None;terminal=rec["kind"]=="terminal"
            stage=dict(**common,shadow_index=i,used=used,discarded=not used,incumbent_loss=s if used else None,
                       challenger_loss=n if used else None,gain=s-n if used else None,cumulative_gain=s-n if used else None,
                       cumulative_valid=24 if used else None,panels_used=1 if used else None)
            if used:
                assert s-n>np.log(10)
                closing=dict(**common,reason="upper",issued_issue_ids=issued,discarded_issue_ids=issued[1:],qualified=True,
                            installed=not terminal,terminal=terminal,effective_issue_id=None if terminal else rec["block"],
                            threshold=np.log(10),action=None if terminal else "refit",cumulative_gain=s-n,cumulative_valid=24,
                            panels_used=1,shadow_issues=len(issued))
            rec["release"]["proposal"]=dict(progress=stage,review=closing)
    review(start,warm,edit,[start-delay])
    review(end-1,edit,last,[end-1-delay])
    return [*issues.values(),*terminals.values()],blocks,terms


class WarmServiceTest(unittest.TestCase):
    def test_both_clocks(self):
        for clock,d in (("delayed",2),("prompt",1)):
            recs,data,terms=fixture(d)
            events,stages,runs,receipt=m.audit_clock(clock,recs,data,terms)
            first,final=events;self.assertEqual(first["proposed_action"],"refit")
            self.assertEqual(first["service_months"],8-d);self.assertLess(first["service_gain_nats"],0)
            self.assertTrue(final["terminal"] and final["qualified"] and not final["installed"])
            self.assertEqual(final["service_months"],0)
            self.assertEqual(sum(s["discarded"] for s in stages),d-1)
            opportunities=receipt["holdout_release_opportunities"]
            self.assertEqual((opportunities["before_another_issue"],opportunities["terminal"]),(8-d,d))
            self.assertEqual(opportunities["outstanding_warm_releases_at_first_issue"],d-1)
            self.assertAlmostEqual(receipt["observed_proposal_minus_reference_nats"],receipt["telescope_proposal_minus_reference_nats"])
            self.assertEqual(receipt["arms"]["empty8"]["installations"],0)
            self.assertNotEqual(receipt["learned_reference"]["residual_coef"],0)
            self.assertTrue(all(r["service_intended"] for r in runs))

    def test_native_source_free_replay_and_output(self):
        import run
        rng=np.random.default_rng(10032)
        cal=[];ys=[]
        for t in range(14):
            full=run.calendar_panel(run.FIRST+t)
            starts=np.arange(0,len(full.cells),16)
            ix=np.column_stack([starts,starts+1]).ravel()
            block=replace(full,stamps=tuple(full.stamps[i] for i in ix),directions=tuple(full.directions[i] for i in ix),
                         cells=full.cells[ix],bits=full.bits[ix])
            cal.append(block)
            sign=block.bits[:,6]^block.bits[:,23]^(block.bits[:,26] if t<9 else block.bits[:,24])
            ys.append((rng.random(len(sign)) < (.15+.7*sign)).astype(np.int8))
        ys[10][:]=-1
        with TemporaryDirectory() as td,patch.object(run,"WARM",6):
            d=Path(td)
            with ExitStack() as stack:
                ledgers=run.Ledgers(stack,d)
                for clock in run.CLOCKS:
                    run.replay(clock,cal,ys,[2*b.bits-1 for b in cal],run.MODES,ledgers)
            (d/"domain.json").write_text(json.dumps(dict(entries=run.ENTRIES,physical_terms=run.PHYSICAL_TERMS)))
            result=m.run(d)
            self.assertEqual(result,m.run(d))
            self.assertGreater(result["stage_rows"],0)
            for clock in m.CLOCKS:
                row=result["clocks"][clock]
                self.assertAlmostEqual(row["observed_proposal_minus_reference_nats"],row["telescope_proposal_minus_reference_nats"])
                self.assertEqual(row["holdout_release_opportunities"]["total"],8)

    def test_changed_initialization_detected(self):
        recs,data,terms=fixture(2)
        recs[0]["arms"]["proposal"]["incumbent_coef"]=.1
        with self.assertRaises(AssertionError):
            m.audit_clock("delayed",recs,data,terms)


if __name__=="__main__":
    unittest.main()
