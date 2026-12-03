"""Evidence, support, interval and terminal checks on invented paired physical-hour panels."""
from contextlib import ExitStack
import csv
from dataclasses import replace
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import mechanism as m
import worker


def emit(folder,empty=False):
    warm=6;count=12 if empty else 25
    rng=np.random.default_rng(21017);blocks=[];ys=[]
    for t in range(count):
        b=worker.panel(worker.FIRST+t);ix=np.linspace(0,len(b.stamps)-1,109,dtype=int)
        b=replace(b,stamps=tuple(b.stamps[i] for i in ix),cells=b.cells[ix],bits=b.bits[ix]);blocks.append(b)
        rate=np.where(b.bits[:,14],.94,.07)
        if 7<=t<=12:rate=1.-rate
        y=np.column_stack((rng.random(len(ix))<rate,rng.random(len(ix))>=rate)).astype("i1")
        y[::15,0]=-1;y[1::13,1]=-1
        if t==10 or empty:y[:]=-1
        ys.append(y)
    cut={}
    for sc in m.SCENARIOS:
        tape=io.StringIO();w=csv.writer(tape,lineterminator="\n");w.writerow(("timestamp","west","east"))
        for t,(b,y) in enumerate(zip(blocks,ys,strict=True)):
            for i,((u,v),st) in enumerate(zip(y,b.stamps,strict=True)):
                if t>=warm:
                    if i%4==0:u=-1
                    if sc=="permanent":v=-1
                w.writerow((st.isoformat(),u if u>=0 else "",v if v>=0 else ""))
        (folder/f"feedback_{sc}.csv.gz").write_bytes(gzip.compress(tape.getvalue().encode(),mtime=0))
        sub=folder/sc;sub.mkdir();cut[sc]={"clocks":{}}
        with patch.object(worker,"WARM",warm),ExitStack() as stack:
            led=worker.Ledgers(stack,sub,sc)
            for clk in m.CLOCKS:
                tp=worker.ReleaseTape(io.StringIO(tape.getvalue()))
                _,_,cut[sc]["clocks"][clk],_,_=worker.replay(sc,clk,blocks,tp,worker.MODES,led)
    for name in ("panels.csv.gz","shadows.csv.gz","split_service.csv.gz","issues.jsonl.gz"):
        with gzip.open(folder/name,"wb") as out:
            for i,sc in enumerate(m.SCENARIOS):
                with gzip.open(folder/sc/name,"rb") as f:
                    if i and ".csv" in name:next(f)
                    out.writelines(f)
    (folder/"commission.json").write_text(json.dumps(dict(scenarios=cut)))



class MechanismTests(unittest.TestCase):
    def test_child_support_and_marginal_loss(self):
        west=np.zeros(72,int);d=np.zeros(72,int)
        west[0]=100;west[71]=100;d[71]=40
        f,detail=m.collect_support(west,d,m.tree.ZERO,True)
        self.assertEqual(detail[(),0],(100,100,0,40))
        self.assertGreater(f["eligible_a_splits"],0)
        self.assertEqual(f["eligible_legacy_splits"],0)
        y=np.array([[0,1],[1,-1],[-1,1],[-1,-1]])
        a=np.array([.6,.4,.9,.5]);b=m.Block("fixture",[],np.array([0,1,2,3]),y,{"base":a},{})
        score=b.parts(a);self.assertAlmostEqual(score["a_loss"],-2*np.log(.4))
        self.assertAlmostEqual(score["complete_a_loss"],-np.log(.4))

    def test_empty_no_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);emit(d,True);r=m.run(d,d)
            self.assertEqual(r["output_rows"]["review_service.csv"],0)
            self.assertEqual(r["output_rows"]["state_runs.csv"],len(m.TREES)*4)
            for sc in m.SCENARIOS:
                x=r["scenarios"][sc]["prompt"]["arms"]["a_support"]
                self.assertEqual(x["loss_on_feedback"]["a_loss"],0);self.assertEqual(x["edits"],0)

    def test_installed_and_retired_originals(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);emit(d);r=m.run(d,d);self.assertEqual(r,m.run(d,d))
            def rows(n):
                with (d/n).open() as f:return list(csv.DictReader(f))
            s=rows("split_parent.csv");st=rows("stage_service.csv");rr=rows("review_service.csv")
            self.assertTrue(any(x["source"]=="confirmed" and x["first_gain_vs_parent"] for x in s))
            self.assertTrue(any(x["source"]=="uninstalled" and not x["first_issue"] for x in s))
            self.assertTrue(any(x["used"]=="False" for x in st))
            self.assertTrue(any(x["also_legacy_eligible"]=="False" for x in s))
            self.assertTrue(all(int(x["history_a_low"])>0 and int(x["history_a_high"])>0 for x in s))
            self.assertTrue(all(x["also_legacy_eligible"]=="True" for x in s if x["arm"]=="legacy"))
            self.assertEqual({x["arm"] for x in rr if x["source"]=="gated"},set(m.GATED))


if __name__=="__main__":unittest.main()
