"""Synthetic delayed and prompt issue ledgers for source-independent outcome auditing."""
import csv
from datetime import datetime, timedelta, timezone
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outcomes as out


def fixture(directory):
    anchor, fixed = 4, 8
    # A protected fill, a repair deletion, then a protected swap and final qualified uninstalled test.
    nominations = {0: ("protected", 8), 2: ("repair", 0), 4: ("protected", 9), 7: ("protected", 14)}
    slots = {arm: [] for arm in out.GATES}
    n = 48
    dates = [datetime(2011, m, 1, tzinfo=timezone.utc)+timedelta(hours=h) for m in range(1, 9) for h in range(n)]
    bits = [[t.hour>=i for i in range(1,24)]+[t.month>=i for i in range(2,13)]
            +[t.weekday()<5,t.weekday()==5,t.weekday()==6] for t in dates]
    groups = np.repeat(np.arange(8), n)
    rows = out.Rows(groups, np.array([d.strftime("%Y-%m") for d in dates]), dates, np.zeros(len(dates)),
                    {"base":np.full(len(dates), .45)}, {}, np.array(bits,dtype=np.int8)*2-1)
    def trajectory(arm, entry):
        return out.forecast(rows, anchor if arm=="protected" else 0, entry)
    y = np.zeros(len(dates), dtype=np.int8)
    for block, (arm, nominee) in nominations.items():
        previous = {"protected":0, "repair":anchor}[arm]
        if slots[arm]:
            previous = slots[arm][-1]
        slots[arm].append(nominee)
        mask = groups==block
        y[mask] = (trajectory(arm, nominee)[mask] > trajectory(arm, previous)[mask]).astype(np.int8)
    y[::n]=-1
    y[groups==1]=-1
    with gzip.open(directory/"panels.csv.gz","wt") as panel, gzip.open(directory/"issues.jsonl.gz","wt") as issues:
        writer=csv.writer(panel)
        writer.writerow(["clock","phase","block","month","issue_time","timestamp","cell","y",
                         *["p_"+a for a in out.ARMS],*["shadow_"+a for a in out.GATES]])
        for clock,delay in (("delayed",2),("prompt",1)):
            incumbent={"protected":0,"repair":anchor}
            pending={}
            for b in range(8+delay):
                terminal=b>=8
                release={}
                if b-delay in pending:
                    arm,old,new=pending.pop(b-delay)
                    valid=(y>=0)&(groups==b-delay)
                    gain=out.total(out.losses(trajectory(arm,old)[valid],y[valid])-out.losses(trajectory(arm,new)[valid],y[valid]))
                    assert gain>=np.log(10)
                    review=dict(block_id=b-delay,incumbent_id=old,nominee_id=new,valid_count=out.count(valid),gain=gain,
                                threshold=float(np.log(10)),qualified=True,terminal=terminal,installed=not terminal,
                                effective_issue_id=None if terminal else b,action=None if terminal else ("fill" if old==0 else "delete" if new==0 else "swap"))
                    release[arm]={"review":review}
                    if not terminal:incumbent[arm]=new
                m=dates[min(b,7)*n].strftime("%Y-%m")
                meta={}
                for arm in out.GATES:
                    nominee=nominations[b][1] if b in nominations and nominations[b][0]==arm else None
                    if nominee is not None:
                        pending[b]=(arm,incumbent[arm],nominee)
                    meta[arm]=dict(anchor_id=anchor,incumbent_id=incumbent[arm],nominee_id=nominee,
                                   pending_review_block=next((k for k,v in pending.items() if v[0]==arm),None))
                meta["fixed"]=dict(anchor_id=anchor,incumbent_id=fixed)
                issues.write(json.dumps(dict(kind="terminal" if terminal else "issue", block=b, month=m,
                                             clock=clock,release=release,arms=meta))+"\n")
                if terminal:continue
                values={"protected":trajectory("protected",incumbent["protected"]),"repair":trajectory("repair",incumbent["repair"]),
                        "anchor":trajectory("repair",anchor),"fixed":trajectory("protected",fixed),"base":rows.p["base"]}
                for i in range(b*n,(b+1)*n):
                    served=[values[a][i] if a in values else (.8 if a=="quarter" else .19) for a in out.ARMS]
                    shadow=[trajectory(a,meta[a]["nominee_id"])[i] if meta[a]["nominee_id"] is not None else "" for a in out.GATES]
                    writer.writerow([clock,"scored",b,m,dates[b*n].isoformat(),dates[i].isoformat(),0,
                                     int(y[i]) if y[i]>=0 else "",*served,*shadow])


class OutcomeTest(unittest.TestCase):
    def test_repair_growth_terminal_missing_and_thresholds(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)
            fixture(path)
            result=out.run(path)
            for clock,value in result["clocks"].items():
                a=value["all"]
                self.assertEqual(len(a["comparisons"]),36)
                self.assertEqual(a["settled"],7*47)
                self.assertEqual(value["months"]["2011-02"]["settled"],0)
                self.assertIsNone(value["months"]["2011-02"]["arms"]["fixed"]["nats_per_1000"])
                actions=a["comparisons"]["quarter_minus_cell72"]["actions"]["0.80"]
                self.assertEqual(actions["action_flips"],7*47)
                self.assertEqual(actions["issued_action_flips"],8*48)
                att=value["attribution"]
                self.assertLess(abs(att["primary_identity"]["discrepancy_nats"]),1e-8)
                self.assertEqual(len(att["by_arm"]["protected"]["installations"]),2)
                self.assertEqual(att["by_arm"]["protected"]["summary"]["terminal_qualified_uninstalled"],1)
                self.assertEqual(att["by_arm"]["repair"]["installations"][0]["action"],"delete")
                self.assertTrue(att["fixed_warm_contender"]["matched_first_install"])
                self.assertGreater(att["by_arm"]["repair"]["installations"][0]["through_horizon"]["materially_changed_valid"],0)
            self.assertEqual(out.run(path),result)


if __name__=="__main__":
    unittest.main()
