"""Synthetic tests for state changes, endpoint witnesses, absent labels and incomplete periods."""
import csv
from datetime import datetime, timedelta, timezone
import gzip
import itertools
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import outcomes as out


def fixture(directory):
    n=48
    dates=[datetime(2012,m,1,tzinfo=timezone.utc)+timedelta(hours=h) for m in range(1,9) for h in range(n)]
    bits=[[t.hour>=j for j in range(1,24)]+[t.month>=j for j in range(2,13)]+[t.weekday()<5,t.weekday()==5,t.weekday()==6] for t in dates]
    groups=np.repeat(np.arange(8),n)
    rows=out.Rows(groups,np.array([t.strftime("%Y-%m") for t in dates]),dates,np.full(len(dates),-1),
                  {"base":np.full(len(dates),.45)}, {},np.array(bits,dtype=np.int8)*2-1)
    anchor=(4,)
    events={0:("mutable_two",anchor,(4,8)),2:("protected_two",anchor,(4,8)),3:("mutable_one",anchor,()),
            4:("mutable_two",(4,8),(4,9)),7:("mutable_two",(4,9),(4,14))}
    P=lambda s:out.probability(rows,s)
    y=np.zeros(len(dates),dtype=np.int8)
    for block,(_,old,new) in events.items():
        mask=groups==block
        y[mask]=(P(new)[mask]>P(old)[mask]).astype(np.int8)
    y[::n]=-1
    y[groups==1]=-1
    with gzip.open(directory/"bounds_inputs.csv.gz","wt",newline="") as f:
        w=csv.writer(f);w.writerow(("timestamp","y","labels","reason"))
        for i,t in enumerate(dates):
            w.writerow((t.isoformat(),str(y[i]) if y[i]>=0 else "",str(y[i]) if y[i]>=0 else ("0","1","01")[i%3],
                        "accepted" if y[i]>=0 else "side_mismatch"))
    with gzip.open(directory/"panels.csv.gz","wt",newline="") as f,gzip.open(directory/"issues.jsonl.gz","wt") as g:
        w=csv.writer(f);w.writerow(["clock","phase","block","month","issue_time","timestamp","cell","y",
                                    *["p_"+a for a in out.ARMS],*["shadow_"+a for a in out.GATES]])
        for clock,delay in (("prompt",1),("delayed",2)):
            states=dict.fromkeys(out.GATES,anchor)
            for block in range(8+delay):
                terminal=block>=8
                origin=block-delay
                rel={}
                if origin in events:
                    a,old,new=events[origin]
                    valid=(groups==origin)&(y>=0)
                    gain=out.total(out.losses(P(old)[valid],y[valid])-out.losses(P(new)[valid],y[valid]))
                    assert gain>=np.log(10)
                    rel[a]={"review":dict(block_id=origin,incumbent_state=old,challenger_state=new,anchor_id=4,
                                          incumbent_loss=out.total(out.losses(P(old)[valid],y[valid])),
                                          challenger_loss=out.total(out.losses(P(new)[valid],y[valid])),
                                          threshold=float(np.log(10)),gain=gain,valid_count=out.count(valid),
                                          effective_issue_id=None if terminal else block,terminal=terminal,qualified=True,installed=not terminal)}
                    if not terminal:states[a]=new
                month=dates[min(block,7)*n].strftime("%Y-%m")
                meta={};shadows={}
                for a in out.GATES:
                    nominee=events[block][2] if block in events and events[block][0]==a else None
                    meta[a]=dict(anchor_id=4,served_state=states[a],nominee_state=nominee,pending_review_block=block if nominee else None)
                    shadows[a]=P(nominee) if nominee is not None else None
                immediate=() if block>=2 else anchor
                meta["mixture"]=dict(components={a:meta[a] for a in ("protected_two","mutable_one")})
                meta["fixed"]=dict(served_state=(4,8),anchor_id=4)
                meta["immediate"]=dict(served_state=immediate,anchor_id=4,nominee_state=None,pending_review_block=None,
                                       immediate_edit=dict(old_state=anchor,new_state=(),effective_issue_id=block) if block==2 else None)
                g.write(json.dumps(dict(block=origin if terminal else block,kind="terminal" if terminal else "issue",clock=clock,
                                        month=month,release=rel,arms=meta))+"\n")
                if terminal:continue
                probs={a:P(state) for a,state in states.items()}
                probs.update(base=P(()),fixed=P((4,8)),anchor=P(anchor),immediate=P(immediate),
                             cell72=np.full(len(y),.19),quarter=np.full(len(y),.8),
                             mixture=.5*(probs["protected_two"]+probs["mutable_one"]))
                for i in np.flatnonzero(groups==block):
                    w.writerow((clock,"scored",block,month,dates[n*block].isoformat(),dates[i].isoformat(),0,"" if y[i]<0 else y[i],
                                *[probs[a][i] for a in out.ARMS],*[shadows[a][i] if shadows[a] is not None else "" for a in out.GATES]))


class OutcomeTest(unittest.TestCase):
    def test_states_witnesses_and_empty_month(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp)
            fixture(d)
            r=out.run(d)
            with gzip.open(d/"bounds_witness.csv.gz","rt") as f:witness=list(csv.DictReader(f))
            for clock,report in r["clocks"].items():
                group=report["all"];bound=group["primary_bounds"]
                self.assertEqual(len(group["comparisons"]),45)
                self.assertEqual(report["months"]["2012-02"]["settled"],0)
                self.assertIsNone(report["months"]["2012-02"]["arms"]["anchor"]["nats_per_1000"])
                self.assertLess(abs(report["attribution"]["primary_identity"]["discrepancy_nats"]),1e-8)
                mutable=report["attribution"]["by_arm"]["mutable_two"]
                self.assertEqual(len(mutable["installations"]),2)
                self.assertEqual(mutable["summary"]["terminal_qualified_uninstalled"],1)
                rows=[x for x in witness if x["clock"]==clock]
                for reg,side in itertools.product(("free","bracket"),("min","max")):
                    col=reg+"_"+side+"_label"
                    for row in rows:
                        self.assertIn(row[col],"01" if reg=="free" else row["allowed_labels"])
                        self.assertEqual(float(row["delta_if_y"+row[col]]),float(row[reg+"_"+side+"_delta"]))
                    summed=sum(float(x[reg+"_"+side+"_delta"]) for x in rows)
                    key="lower_nats" if side=="min" else "upper_nats"
                    self.assertAlmostEqual(bound["accepted_only_nats"]+summed,bound[reg][key],places=10)
                self.assertLessEqual(bound["free"]["lower_nats"],bound["bracket"]["lower_nats"])
                self.assertLessEqual(bound["bracket"]["upper_nats"],bound["free"]["upper_nats"])
            self.assertEqual(r,out.run(d))


if __name__=="__main__":
    unittest.main()
