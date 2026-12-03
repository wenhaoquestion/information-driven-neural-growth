"""Synthetic original-panel reviews covering eligibility, reversals, all-missing and terminal cases."""
import copy
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mechanism as m


def fixture():
    # At cell 72 (weekday, noon, north), both signs of pair (0,23) are positive.
    entries=[None,(0,23,1.),(0,23,-1.)]
    table=m.offsets(entries)
    truth=[1,1,0,-1,0,1,1]
    data={};records=[]
    for t,y in enumerate(truth):
        p={a:np.full(20,.5) for a in (*m.HEADS,*m.CALENDARS)}
        b=m.Block("2001-%02d"%(t+1),["2001-01-01T12:00:00+00:00"]*20,["north"]*20,
                  np.full(20,72),np.full(20,y,dtype=np.int8),p,{},table)
        data[t]=b
        if not t:continue
        arms={a:dict(anchor_id=0,incumbent_id=0,nominee_id=None,served_state=(),pending_review_block=None,
                     nominee_state=None,ranking=None,immediate_edit=None) for a in m.HEADS}
        records.append(dict(kind="issue",block=t,month=b.month,due=t-1,arms=arms,release={}))
    records.append(dict(kind="terminal",block=6,due=6,release={},month=data[6].month))
    lookup={r["block"]:r for r in records if r["kind"]=="issue"}
    for t in range(1,7):
        state=0 if t<2 else 1 if t<5 else 2
        for arm,idx in [("parent",state),("fixed_pair",1),("immediate",1)]:
            lookup[t]["arms"][arm].update(incumbent_id=idx,served_state=(idx,) if idx else ())
            data[t].p[arm]=data[t].probabilities(0,idx)
    def rank(t,old,new,history):
        h=m.effect(data,history,0,old,new)
        assert h["gain_nats"]>math.log(10)
        return dict(block_id=t,incumbent_id=old,winner_id=new,incumbent_loss=h["old_nats"],winner_loss=h["new_nats"],
                    incumbent_rounded_loss=round(h["old_nats"],10),winner_rounded_loss=round(h["new_nats"],10),
                    strict=True,history_block_ids=history,history_valid_rows=h["settled"])
    lookup[1]["arms"]["immediate"].update(ranking=rank(1,0,1,[0]),
        immediate_edit=dict(old_id=0,new_id=1,effective_issue_id=1,action="fill"))
    for t,old,new,hist in [(1,0,1,[0]),(3,1,2,[2]),(4,1,2,[2,3]),(6,2,1,[5])]:
        b=data[t]
        lookup[t]["arms"]["parent"].update(nominee_id=new,nominee_state=(new,),pending_review_block=t,ranking=rank(t,old,new,hist))
        b.shadow["parent"]=b.probabilities(0,new).copy()
        s=m.nats(b.p["parent"],b.y);v=m.nats(b.shadow["parent"],b.y);valid=int((b.y>=0).sum())
        eligible=valid>0 and s-v>=math.log(10)
        terminal=t==6;installed=eligible and not terminal
        rec=records[-1] if terminal else lookup[t+1]
        rec["release"]["parent"]=dict(review=dict(block_id=t,incumbent_id=old,nominee_id=new,anchor_id=0,
            incumbent_loss=s,challenger_loss=v,gain=s-v,threshold=math.log(10),valid_count=valid,terminal=terminal,
            qualified=eligible,installed=installed,effective_issue_id=t+1 if installed else None,
            action=("fill" if old==0 else "swap") if installed else None))
    return records,data,entries


class MechanismTest(unittest.TestCase):
    def test_revisited_terminal_and_service(self):
        records,data,entries=fixture()
        reviews,runs,result=m.audit_clock("prompt",records,data,entries)
        parent=[r for r in reviews if r["arm"]=="parent"]
        self.assertEqual([r["fresh_direction"] for r in parent],["better","unobserved","better","better"])
        self.assertEqual([r["service_months"] for r in parent],[3,0,2,0])
        self.assertEqual([r["suffix_months"] for r in parent],[5,0,2,0])
        self.assertEqual(parent[2]["prior_tests_of_same_edge"],1)
        self.assertTrue(parent[-1]["terminal"] and parent[-1]["qualified"] and not parent[-1]["installed"])
        self.assertEqual(parent[0]["service_direction"],"worse")
        self.assertEqual(result["arms"]["parent"]["first_residual_month"],data[2].month)
        self.assertEqual(result["arms"]["parent"]["first_residual_run_months"],3)
        self.assertAlmostEqual(result["observed_parent_minus_flat_nats"],result["telescope_parent_minus_flat_nats"])
        self.assertEqual(len([r for r in runs if r["arm"]=="fixed_pair"]),1)
        self.assertEqual(len([r for r in reviews if r["arm"]=="immediate"]),1)

    def test_mismatched_original_shadow_or_history_fails(self):
        records,data,entries=fixture()
        altered=copy.deepcopy(records)
        altered[0]["arms"]["parent"]["ranking"]["incumbent_loss"]+=.1
        with self.assertRaises(ValueError):m.audit_clock("prompt",altered,data,entries)
        data[1].shadow["parent"][0]=.2
        with self.assertRaises(AssertionError):m.audit_clock("prompt",records,data,entries)


if __name__=="__main__":
    unittest.main()
