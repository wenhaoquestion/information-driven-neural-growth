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
    warm=6;count=12 if empty else 34
    rng=np.random.default_rng(22017);blocks=[];ys=[]
    for t in range(count):
        b=worker.panel(worker.FIRST+t);ix=np.linspace(0,len(b.stamps)-1,109,dtype=int)
        b=replace(b,stamps=tuple(b.stamps[i] for i in ix),cells=b.cells[ix],bits=b.bits[ix]);blocks.append(b)
        rate=np.where(b.bits[:,14],0.32,0.08)
        if 7<=t<17:rate=np.full(len(ix),.77)
        if t>=26:rate=np.where(b.bits[:,12],.15,.83)
        y=np.column_stack((rng.random(len(ix))<rate,rng.random(len(ix))>=rate)).astype("i1")
        y[::15,0]=-1;y[1::13,1]=-1
        if t==10 or empty:y[:]=-1
        ys.append(y)
    cut={}
    for sc in m.SCENARIOS:
        tape=io.StringIO();w=csv.writer(tape,lineterminator="\n");w.writerow(("timestamp","north","south"))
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
    def test_inclusive_gates_and_terminal(self):
        import math
        h=math.log(20);b=math.log(10)
        self.assertEqual(m.crossing(0,0,3,True,h),"terminal_censored")
        self.assertEqual(m.crossing(0,0,4,True,h),"horizon")
        self.assertEqual(m.crossing(h,1,4,True,h),"upper")
        self.assertEqual(m.crossing(-h,1,4,False,h),"lower")
        # P=I implies identical principal choices. T=P eliminates all branch gain.
        self.assertEqual(set(m.dispositions(h,h,0).values()),{"T"})
        self.assertEqual(m.dispositions(h,0,h),dict(unguarded="T",guarded="P",unguarded_no_fallback="T",guarded_no_fallback="I"))
        self.assertEqual(m.dispositions(0,-h,h),dict(unguarded="P",guarded="P",unguarded_no_fallback="I",guarded_no_fallback="I"))
        self.assertEqual(m.dispositions(h,b,h-b)["guarded"],"T")

    def test_no_evidence_and_empty_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);emit(d,True);s=m.run(d,d)
            for n in ("review_service.csv","stage_service.csv","split_parent.csv"):
                self.assertEqual(s["output_rows"][n],0)
                self.assertGreater(len((d/n).read_text().splitlines()[0].split(",")),10)
            self.assertEqual(s["output_rows"]["state_runs.csv"],len(m.TREES)*2)

    def test_original_role_and_first_service(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);emit(d);s=m.run(d,d);self.assertEqual(s,m.run(d,d))
            def rows(name):
                with (d/name).open() as f:return list(csv.DictReader(f))
            splits=rows("split_parent.csv");stages=rows("stage_service.csv");events=rows("review_service.csv")
            self.assertTrue(any(x["used"]=="False" for x in stages))
            self.assertTrue(any(x["source"]=="confirmed" and x["first_gain_tp"] for x in splits))
            self.assertTrue(any(x["source"]=="retained" and x["selected_vs_retaining"] in ("0.0","0") for x in splits))
            self.assertTrue(any(x["source"]=="fallback" and x["decision_role"]=="P" for x in splits))
            self.assertTrue(any(x["source"]=="terminal" and not x["first_issue"] for x in splits))
            self.assertTrue(any(x["guarded_choice"]!=x["unguarded_choice"] for x in events))
            self.assertTrue(any(x["source"]=="warm" for x in splits))


if __name__=="__main__":unittest.main()
