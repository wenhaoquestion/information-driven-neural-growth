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
    rng=np.random.default_rng(20017);blocks=[];ys=[]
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
        tape=io.StringIO();w=csv.writer(tape,lineterminator="\n");w.writerow(("timestamp","north","south"))
        for t,(b,y) in enumerate(zip(blocks,ys,strict=True)):
            for i,((u,v),st) in enumerate(zip(y,b.stamps,strict=True)):
                if sc=="masked" and t>=warm:
                    if i%4==0:u=-1
                    elif i%4<=2:v=-1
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
    def test_likelihood_under_all_available_subsets(self):
        p=np.tile(np.array([.13,.27,.05,.55]),(10,1));y=np.array([[0,0],[1,0],[0,1],[1,1],[0,-1],[1,-1],[-1,0],[-1,1],[-1,-1],[-1,-1]])
        block=m.Block("example",[],np.arange(10),y,{"base":p})
        score=block.score(m.tree.ZERO)
        self.assertAlmostEqual(score["single"],-np.log([.18,.82,.40,.60]).sum())
        self.assertAlmostEqual(score["coarsened"],-np.log([.13,.27,.05,.55,.18,.82,.40,.60]).sum())
        self.assertEqual(block.n,dict(complete=4,discordant=2,north_only=2,south_only=2,neither=2))
        diff=m.amounts({0:block},[0],(1,0,(0,3),(0,7)),m.tree.ZERO)
        self.assertAlmostEqual(diff["observed_gain"],diff["coarsened_gain"])
        self.assertAlmostEqual(diff["complete_gain"],diff["joint_gain"])

    def test_empty_branches(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);emit(d,True);result=m.run(d,d)
            self.assertEqual(result["output_rows"]["review_service.csv"],0)
            self.assertEqual(result["output_rows"]["state_runs.csv"],len(m.TREES)*4)
            for sc in m.SCENARIOS:
                a=result["scenarios"][sc]["delayed"]["arms"]["obs"]
                self.assertEqual(a["multi_leaf_months"],0);self.assertEqual(a["no_eligible_splits_rank_calls"],6)

    def test_four_branches_and_original_fresh_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);emit(d);result=m.run(d,d);self.assertEqual(result,m.run(d,d))
            def table(name):
                with (d/name).open() as f:return list(csv.DictReader(f))
            reviews=table("review_service.csv");splits=table("split_parent.csv");stages=table("stage_service.csv")
            self.assertEqual({r["arm"] for r in reviews if r["source"]=="gated"},set(m.GATED))
            self.assertTrue(any(r["source"]=="confirmed" and r["gain_vs_parent"] for r in splits))
            self.assertTrue(any(r["source"]=="uninstalled" and not r["first_service"] for r in splits))
            self.assertTrue(any(r["used"]=="False" for r in stages))
            self.assertTrue(any(r["north_only"]!="0" and r["confirm_objective"]=="observed" for r in stages))
            self.assertTrue(all(int(r["historical_discordant_low"])>0 and int(r["historical_discordant_high"])>0 for r in splits))
            self.assertEqual({r["scenario"] for r in stages},set(m.SCENARIOS))


if __name__=="__main__":unittest.main()
