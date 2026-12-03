"""Exercise the original issuance API on invented panels, including partial and absent pairs."""
import csv
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import mechanism as m
import run as driver


class MechanismTests(unittest.TestCase):
    def test_conditioning_and_empty(self):
        y=np.array([[1,0],[0,1],[1,1],[0,0],[-1,1],[0,-1],[-1,-1]])
        q=np.tile([.2,.3,.1,.4],(len(y),1))
        block=m.Block("fixture",[],np.arange(len(y)),y,{"base":q})
        self.assertEqual((block.ncomplete,block.ndiscord),(4,2))
        new=(1,0,(0,4),(0,8))
        g=m.span({0:block},[0],new,m.ZERO)
        self.assertAlmostEqual(g["conditional_gain"],g["joint_gain"])
        self.assertEqual(m.span({0:block},[],new,m.ZERO)["complete"],0)
        self.assertAlmostEqual(block.score(m.ZERO)["joint"],-np.log([.2,.3,.1,.4]).sum())
        self.assertAlmostEqual(block.score(m.ZERO)["conditional"],-np.log([.75,.25]).sum())

    def test_all_missing_preserves_every_no_growth_month(self):
        warm=3;blocks=[];labels=[]
        for t in range(7):
            b=driver.panel(driver.FIRST+t)
            b=replace(b,stamps=b.stamps[:14],cells=b.cells[:14],bits=b.bits[:14])
            blocks.append(b);labels.append(np.full((14,2),-1,dtype=np.int8))
        with tempfile.TemporaryDirectory() as tmp,patch.object(driver,"WARM",warm):
            out=Path(tmp);cuts={}
            with ExitStack() as stack:
                ledgers=driver.Ledgers(stack,out)
                for clock in driver.CLOCKS:
                    _,_,cuts[clock],_,_=driver.replay(clock,blocks,labels,driver.MODES,ledgers)
            driver.write_json(out/"commission.json",cuts)
            result=m.run(out)
            self.assertEqual(result["output_counts"],dict.fromkeys(
                ("review_service.csv","stage_service.csv","split_parent.csv"),0)|{"state_runs.csv":18})
            for clock in driver.CLOCKS:
                for arm in m.TREES:
                    a=result["clocks"][clock]["arms"][arm]
                    self.assertEqual((a["changes"],a["multi_leaf_months"],a["observed"]["joint"]),(0,0,0.))

    def test_two_clocks_release_and_records(self):
        rng=np.random.default_rng(1409);warm=6;count=22
        blocks=[];labels=[]
        for t in range(count):
            b=driver.panel(driver.FIRST+t)
            idx=np.linspace(0,len(b.stamps)-1,115,dtype=int)
            b=replace(b,stamps=tuple(b.stamps[i] for i in idx),cells=b.cells[idx],bits=b.bits[idx])
            # Opposite directions and discontinuous changes produce fresh wins and losses.
            shape=np.where(b.bits[:,16],.93,.07)
            rate=shape if t<8 or t>13 else 1.-shape
            north=rng.random(len(idx))<rate
            south=rng.random(len(idx))<(1.-rate)
            y=np.column_stack((north,south)).astype(np.int8)
            y[::13,0]=-1;y[2::11,1]=-1
            if t==10:y[:]=-1
            blocks.append(b);labels.append(y)
        with tempfile.TemporaryDirectory() as tmp,patch.object(driver,"WARM",warm):
            out=Path(tmp);cuts={}
            with ExitStack() as stack:
                ledgers=driver.Ledgers(stack,out)
                for clock in driver.CLOCKS:
                    _,_,cuts[clock],_,_=driver.replay(clock,blocks,labels,driver.MODES,ledgers)
            driver.write_json(out/"commission.json",cuts)
            results=m.run(out)
            self.assertEqual(results,m.run(out))
            def rows(name):
                with (out/name).open(newline="") as f:
                    return list(csv.DictReader(f))
            reviews=rows("review_service.csv");stages=rows("stage_service.csv")
            splits=rows("split_parent.csv")
            self.assertTrue(any(r["installed"]=="True" and r["source"]=="confirmed" for r in reviews))
            self.assertTrue(any(r["installed"]=="False" for r in reviews))
            self.assertTrue(any(r["used"]=="False" for r in stages))
            self.assertTrue(any(r["complete"]=="0" for r in stages))
            self.assertTrue(any(r["source"]=="warm" for r in splits))
            self.assertTrue(any(r["source"]=="confirmed" for r in splits))
            self.assertTrue(all(int(r["history_discordant_low"])>0 for r in splits))
            self.assertEqual(results["clocks"]["delayed"]["terminal_releases"],2)
            self.assertEqual(results["clocks"]["prompt"]["terminal_releases"],1)
            self.assertEqual(sum(len(v["arms"]) for v in results["clocks"].values()),26)


if __name__=="__main__":unittest.main()
