"""Verify sampled streams, warm cuts and every legal small-catalog historical alternative."""
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import unittest

import numpy as np

import generator_fixture as f

HERE=Path(__file__).resolve().parent
RESULT={}


def close(a,b,tol=3e-10):
    np.testing.assert_allclose(a,b,rtol=0,atol=tol)


def path(d,mode,rows):
    from generator_head import GeneratorHead
    head=GeneratorHead(f.J,mode,d,f.W)
    o=f.Oracle(mode);tickets={};nvals=0;mismatch=0.;searched=0
    for op,t,tail in f.schedule(len(rows),d):
        q,z,y=rows[t]
        if op=="issue":
            qq=q.copy();zz=z.copy();p,sh,target=o.issue(t,q,z)
            panel=head.issue(t,qq,zz)
            assert tuple(head.entries)==f.CAT
            assert panel.nominee_id==target and panel.incumbent_id==o.r and panel.pending_review_block==o.pending
            assert tuple(panel.served_state)==tuple(k for k in (o.a,o.r) if k)
            if target is not None:assert tuple(panel.challenger_state)==tuple(k for k in (o.a,target) if k)
            rank=o.ranks[-1] if o.ranks and o.ranks[-1]["t"]==t else None
            assert (rank is None)==(panel.ranking is None)
            if rank:
                g=panel.ranking
                assert g["strict"]==rank["strict"] and g["winner_id"]==rank["best"]
                assert g["incumbent_id"]==rank["old"] and list(g["history_block_ids"])==rank["history"]
                assert g["neighborhood_size"]==rank["size"]
                assert g["history_valid_rows"]==sum(sum(v is not None for v in rows[b][2]) for b in rank["history"])
                approx=head.neighborhood_losses();assert set(approx)==set(o.ids)
                close([approx[k] for k in o.ids],[o.candidates[k] for k in o.ids],2e-9)
                searched+=len(approx)
            if t==f.W and mode!="base":
                s=o.snapshot;c=head.commission_receipt
                assert c["anchor_id"]==s["a"] and c["ranked_parent_id"]==s["p"] and head.generator_pair==s["generator"]
                assert list(head.residual_ids)==s["eligible"]==list(c["eligible_residual_ids"])
                assert c["selected_residual_id"]==s["warm_residual"]
                assert list(c["arrived_warm_block_ids"])==s["arrived"] and list(c["pending_warm_block_ids"])==list(range(t-d+1,t))
                close(c["original_scores_at_cut"],s["raw"])
                if s["residual"] is not None:close(c["residual_scores_at_cut"],s["residual"])
            assert not panel.probabilities.flags.writeable
            if sh is None:assert panel.shadow_probabilities is None
            else:
                close(panel.shadow_probabilities,sh,2e-14)
                assert not panel.shadow_probabilities.flags.writeable
            mismatch=max(mismatch,float(np.max(abs(panel.probabilities-p))))
            nvals+=len(p)
            tickets[t]=(panel,p,sh);qq[:]=.02;zz*=-1
        else:
            panel,p,sh=tickets.pop(t)
            close(panel.probabilities,p,2e-14)
            if sh is not None:close(panel.shadow_probabilities,sh,2e-14)
            r=head.release(t,y,terminal=tail);expected=o.release(t,y,tail)
            g=r["review"];assert (g is None)==(expected is None)
            assert r["valid_count"]==sum(v is not None for v in y)
            if g:
                assert (g["incumbent_id"],g["nominee_id"],g["effective_issue_id"])==(expected["old"],expected["new"],expected["effective"])
                assert (g["qualified"],g["installed"],g["valid_count"],g["terminal"])==(expected["qualified"],expected["installed"],expected["valid"],expected["terminal"])
                close(g["gain"],expected["gain"])
    assert not tickets and mismatch<2e-14
    return o,dict(issued_cases=nvals,compared_historical_candidate_losses=searched,maximum_probability_error=mismatch)


class Technical(unittest.TestCase):
    def test_warm_history_rankings_forecasts(self):
        rows=f.make_blocks();source=json.loads((HERE/"generator_fixture.json").read_text())
        expected=json.loads(json.dumps(f.tables()))
        assert source==expected
        for d in (2,1):
            arms={}
            for m in f.MODES:
                o,arm=path(d,m,rows)
                arm["nominations"]=len(o.reviews);arm["installs"]=sum(e["installed"] for e in o.reviews)
                arms[m]=arm
            r=source["clocks"][str(d)]
            self.assertEqual(r["served_parent"]["cut"]["anchor"],0 if d==2 else 4)
            self.assertEqual(r["ranked_generator"]["cut"]["ranked"],2 if d==2 else 4)
            if d==2:
                self.assertEqual(r["served_parent"]["cut"]["eligible"],[0])
                self.assertGreater(len(r["ranked_generator"]["cut"]["eligible"]),1)
                self.assertGreater(arms["ranked_generator"]["installs"],0)
            else:self.assertEqual(r["served_parent"],r["ranked_generator"])
            cut=r["flat"]["cut"]
            self.assertEqual(cut["full_cube_functions"],len(cut["eligible"]))
            self.assertLess(cut["issue_panel_functions"],cut["full_cube_functions"])
            RESULT[str(d)]=arms

    def test_qualifying_terminal_and_no_valid(self):
        rows=f.make_blocks()
        for d in (2,1):
            ref,_=path(d,"flat",rows)
            origin=next(e["issue"] for e in ref.reviews if e["qualified"])
            stream=list(rows[:origin+1]);short,_=path(d,"flat",stream)
            e=short.reviews[-1]
            assert e["terminal"] and e["qualified"] and not e["installed"] and e["effective"] is None
            q,z,yy=stream[-1];stream[-1]=(q,z,[None]*len(yy))
            fresh,_=path(d,"flat",stream)
            e=fresh.reviews[-1];assert e["valid"]==0 and not e["qualified"] and not e["installed"] and e["gain"]==0.
        RESULT["terminal_and_missing_both_clocks"]=True


if __name__=="__main__":
    res=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Technical))
    if not res.wasSuccessful():raise SystemExit(1)
    files=(Path(__file__),HERE/"generator_fixture.py",HERE/"generator_fixture.json",HERE/"generator_head.py")
    (HERE/"verification.json").write_text(json.dumps(dict(status="PASS",checks=RESULT,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2)+"\n")
