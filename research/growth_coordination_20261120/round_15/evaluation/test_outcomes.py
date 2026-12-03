"""Hand-constructed directional forecasts exercise ordinary and terminal replacement branches."""
from datetime import datetime, timedelta, timezone
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import outcomes as score


def fixture(terminal):
    # A reverse on the same pair removes the old signed ID entirely from K.
    incumbent, cut, proposed = (4,), (), (1,)
    direction = np.tile(["north","south"], 40)
    start = datetime(2010, 1, 4, tzinfo=timezone.utc)
    stamps = [start+timedelta(hours=i//2) if i<64 else start+timedelta(days=31,hours=(i-64)//2) for i in range(80)]
    signs = np.array([[int(s.hour>=j) for j in range(1,24)] +
                      [int(s.weekday()<5),int(s.weekday()==5),int(s.weekday()==6),int(dr=="north")]
                      for s,dr in zip(stamps,direction,strict=True)],dtype=np.int8)*2-1
    aligned = np.arange(80)<28
    y = np.where(signs[:,0]*signs[:,23]>0,aligned,~aligned).astype(np.int8)
    y[-9:] = -1
    block = np.repeat([0,1],[64,16])
    month = np.where(block==0,"2010-01","2010-02")
    rows=score.Rows(block,month,stamps,y,{"base":np.full(80,.5)}, {},signs,direction,{})
    probs={s:score.probability(rows,s) for s in (incumbent,cut,proposed)}
    common=np.s_[:64]
    l={s:score.total(score.losses(p[common],y[common])) for s,p in probs.items()}
    gains=[l[incumbent]-l[proposed],l[incumbent]-l[cut],l[cut]-l[proposed]]
    assert gains[0]>math.log(20) and gains[1]>math.log(20) and gains[2]<0
    issues=[dict(kind="issue",block=b,month=month[0 if b==0 else -1],arms={},release={}) for b in (0,1)]
    close=dict(kind="terminal",block=0,month="2010-01",release={}) if terminal else issues[1]
    for a in score.ARMS:
        if a!="base":
            rows.p[a]=probs[incumbent].copy()
        for issue in issues:
            issue["arms"][a]=dict(anchor_id=4,served_state=incumbent,nominee_state=None,cut_state=None)
    for a in score.GATES:
        rows.shadow[a]=np.full(80,np.nan)
        if a=="protected_two":
            continue
        rows.shadow[a][common]=probs[proposed][common]
        issues[0]["arms"][a].update(nominee_state=proposed,cut_state=cut)
        branch,cause=("K","fallback") if a=="separate" else ("S","retain") if a=="no_fallback" else ("T","joint")
        choice={"S":incumbent,"K":cut,"T":proposed}[branch]
        installed=branch!="S" and not terminal
        state=choice if installed else incumbent
        rows.p[a][64:]=probs[state][64:]
        issues[1]["arms"][a]["served_state"]=state
        close["release"][a]=dict(review=dict(block_id=0,incumbent_state=incumbent,cut_state=cut,challenger_state=proposed,
             incumbent_loss=l[incumbent],challenger_loss=l[proposed],cut_loss=l[cut],
             proposed_action="replace",gain_st=gains[0],gain_sk=gains[1],gain_kt=gains[2],valid_count=64,
             threshold=math.log(20 if a in ("strict",*score.CUT_ARMS) else 10),
             incremental_threshold=math.log(10) if a in score.CUT_ARMS else None,
             fallback_threshold=math.log(20) if a=="separate" else None,anchor_id=4,decision_branch=branch,
             decision_state=choice,cause=cause,qualified=branch!="S",installed=installed,terminal=terminal,
             effective_issue_id=1 if installed else None,result_state=state,installed_state=choice if installed else None))
    for a in score.CUT_ARMS:
        rows.cuts[a]=probs[cut].copy()
    rows.p["mixture"]=.5*(rows.p["protected_two"]+rows.p["mutable_one"])
    for issue in issues:
        issue["arms"]["mixture"]["components"]={a:issue["arms"][a] for a in ("protected_two","mutable_one")}
    return rows,issues+([close] if terminal else [])


class DirectionalOutcomes(unittest.TestCase):
    def test_fallback_terminal_and_primary_identity(self):
        for terminal in (False,True):
            rows,recs=fixture(terminal)
            all_rows=np.ones(len(rows.y),dtype=bool)
            paired=score.summary(rows,all_rows)["comparisons"]["separate_minus_joint"]["paired_nats"]
            att=score.attribution(rows,recs,paired)
            self.assertAlmostEqual(att["primary_identity"]["suffix_contribution_nats"],paired)
            sep=att["by_arm"]["separate"]
            self.assertEqual(sep["summary"]["fallback_installations"],int(not terminal))
            self.assertEqual(sep["summary"]["terminal_qualified_uninstalled"],int(terminal))
            self.assertEqual(att["by_arm"]["no_fallback"]["summary"]["installations"],0)
            if not terminal:
                event,=sep["installations"]
                self.assertEqual(event["effective_state"],())
                self.assertEqual(event["replacement_followup_until_next_change"]["challenger_minus_cut"]["intended"],16)
            else:
                self.assertEqual(paired,0.)

    def test_directional_witnesses_and_no_valid_denominator(self):
        rows,_=fixture(False)
        items=[dict(reason="test") for _ in rows.y]
        ends,witness=score.endpoint_rows(rows,items,"delayed")
        self.assertEqual(len(witness),9)
        for w in witness:
            self.assertEqual(w["free_min_delta"],min(w["delta_if_y0"],w["delta_if_y1"]))
            self.assertEqual(w["free_max_delta"],max(w["delta_if_y0"],w["delta_if_y1"]))
        mask=rows.y<0
        b=score.bounds(rows,mask,ends,0.)
        self.assertLess(b["free"]["lower_nats"],b["free"]["upper_nats"])
        g=score.summary(rows,mask)
        self.assertEqual(len(g["comparisons"]),78)
        self.assertIsNone(g["comparisons"]["separate_minus_joint"]["nats_per_1000"])


if __name__=="__main__":
    unittest.main()
