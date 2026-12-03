"""Arbitrary synthetic rows for both sites, an empty archive and divergent nominee dispositions."""
from contextlib import ExitStack
import csv
from dataclasses import replace
import gzip
import hashlib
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


def write_fixture(folder,site,empty=False):
    warm=6;resource,*fields=m.SITE[site]
    release,assessment=io.StringIO(),io.StringIO()
    tape,audit=csv.writer(release),csv.writer(assessment)
    tape.writerow(("timestamp",*fields));audit.writerow(("timestamp",*fields,"A_reason","B_reason","A_count","B_count"))
    rng=np.random.default_rng(22017);blocks=[]
    for t in range(12 if empty else 34):
        b=worker.panel(worker.month_start(site)+t)
        ix=np.linspace(0,len(b.stamps)-1,109,dtype=int)
        b=replace(b,stamps=tuple(b.stamps[i] for i in ix),cells=b.cells[ix],bits=b.bits[ix]);blocks.append(b)
        rate=np.where(b.bits[:,14],.32,.08)
        if 7<=t<17:rate=np.full(len(ix),.77)
        if t>=26:rate=np.where(b.bits[:,12],.15,.83)
        y=np.column_stack((rng.random(len(ix))<rate,rng.random(len(ix))>=rate)).astype("i1")
        y[::15,0]=-1;y[1::13,1]=-1
        if empty or t==10:y[:]=-1
        for (x,y),stamp in zip(y,b.stamps):
            s=stamp.isoformat();day=s[:10]
            held=t>=warm and hashlib.sha256(f"R23-A|{resource}|{day}".encode()).digest()[0]<64
            v=None if x<0 else int(x);w=None if y<0 else int(y)
            audit.writerow((s,v,w,"accepted" if v is not None else "absent","accepted" if w is not None else "absent",
                            None if v is None else v*25,None if w is None else w*25))
            tape.writerow((s,None if held else v,None if t>=warm else w))
    for n,data in (("assessment",assessment),("feedback",release)):
        (folder/(n+".csv.gz")).write_bytes(gzip.compress(data.getvalue().encode(),mtime=0))
    cut={}
    with patch.object(worker,"WARM",warm),ExitStack() as stack:
        led=worker.Ledgers(stack,folder,"permanent")
        for clock in m.CLOCKS:
            tp=worker.ReleaseTape(io.StringIO(release.getvalue()),site)
            _,_,cut[clock],_,_=worker.replay("permanent",clock,blocks,tp,worker.MODES,led)
    (folder/"commission.json").write_text(json.dumps(dict(scenarios=dict(permanent=dict(clocks=cut)))))


def table(d,n):
    with (d/n).open() as f:return list(csv.DictReader(f))


class Service(unittest.TestCase):
    def test_empty_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);write_fixture(d,"thomas",True);r=m.run("thomas",d,d)
            self.assertEqual(r["output_rows"]["issued_shadow_prices.csv"],0)
            self.assertTrue(all(x["future_issue_opportunity"]=="False" for x in table(d,"switch_opportunities.csv")))
            self.assertEqual(r["output_rows"]["state_runs.csv"],len(m.TREES)*2)

    def test_conditioned_and_retired(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);write_fixture(d,"fremont");r=m.run("fremont",d,d)
            self.assertEqual(r,m.run("fremont",d,d))
            st=table(d,"stage_service.csv");sw=table(d,"switch_opportunities.csv");pr=table(d,"issued_shadow_prices.csv")
            self.assertTrue(any(x["used"]=="False" for x in st))
            self.assertTrue(any(x["future_issue_opportunity"]=="True" for x in sw))
            self.assertTrue(any(x["kind"]=="terminal" and x["future_issue_opportunity"]=="False" for x in sw))
            self.assertTrue(any(x["kind"]=="first_service" and x["sample"]=="withheld" and int(x["known"])>0 for x in pr))
            self.assertTrue(any(x["known"]=="0" and x["gain_ti"]=="0.0" and x["nominee_loss"]=="" for x in pr))
            for released,held,total in zip(pr[::3],pr[1::3],pr[2::3],strict=True):
                self.assertEqual(int(total["known"]),int(held["known"])+int(released["known"]))
                self.assertAlmostEqual(float(total["gain_ti"]),float(released["gain_ti"])+float(held["gain_ti"]),places=10)

if __name__=="__main__":unittest.main()
