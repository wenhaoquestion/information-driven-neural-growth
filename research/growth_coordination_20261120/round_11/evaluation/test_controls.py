"""Three control paths on invented historical dates and binary labels only."""
from datetime import datetime,timedelta
from pathlib import Path
import sys
import unittest

import controls


def sample():
    Ftrl,_,_,_=controls.previous.implementations()
    from benchmark import location_tags
    from features import feature_bits
    from branch import CalibratedGrowth
    tree=CalibratedGrowth(45)
    ftrl=Ftrl()
    warm,cases,keys=[],[],[]
    visits={}
    for i in range(382):
        stamp=datetime(1994,1,1)+timedelta(hours=i)
        lag=None if i%9==8 else (0,25,50,100,150,200,300,450)[i%9]
        work=stamp.weekday()<5
        bits=feature_bits(stamp,work,lag)
        tag=location_tags(stamp,work,lag)
        p=ftrl.forecast(tag)
        y=int(bits[4] and not bits[16])
        keys.append(tag)
        _,r=tree.forecast(p,bits)
        if i<282:
            tree.update(p,bits,y,r)
            warm.append((p,bits,y))
        else:
            visits[r]=visits.get(r,0)+1
            cases.append((stamp,p,bits,y,r,visits[r]))
        ftrl.update(tag,p,y)
    warm=[(tree.forecast(p,x)[1],p,x,y) for p,x,y in warm]
    return tree,warm,cases,keys


class NativeControls(unittest.TestCase):
    def test_three_native_models_and_standalone_costs(self):
        tree,warm,cases,tags=sample()
        issued,r,t=controls.controls(tree,warm,cases,tags=iter(tags))
        self.assertEqual([c[1] for c in cases],[z[controls.FTRL] for z in issued])
        self.assertEqual(set(r["final"]),{controls.FULL,controls.ADD,controls.FTRL})
        self.assertEqual(set(issued[0]),set(r["final"]))
        self.assertEqual(r["shared_warm_router"]["updates"],len(warm))
        self.assertEqual(r["final"][controls.FULL]["candidate_pairs"],45*len(cases))
        self.assertEqual(r["warm"][controls.ADD]["additive_warm_dictionary_input_values"],45*len(warm))
        self.assertEqual(r["final"][controls.FTRL]["update_tag_reads"],8*len(cases))
        self.assertEqual(len({tuple(q["order"]) for q in t["passes"]}),3)
        for rep in t["passes"]:
            ftrl=rep["operation_ns"][controls.FTRL]
            router=sum(rep["shared_router_ns"].values())
            for arm in (controls.ADD,controls.FULL):
                work=rep["operation_ns"][arm]
                self.assertEqual(work["standalone_warm_ns"],work["commission_ns"]+router+ftrl["commission_ns"])
        self.assertEqual(r["identical_passes"],3)

    def test_original_input_and_scoring_clocks(self):
        tree,warm,cases,tags=sample()
        with self.assertRaisesRegex(ValueError,"source FTRL keys"):
            controls.controls(tree,warm,cases,tags=[((99,),)]+tags[1:])
        s,q,x,y,r,local=cases[2]
        cases[2]=(s,q+.01,x,y,r,local)
        with self.assertRaisesRegex(ValueError,"scored FTRL"):
            controls.controls(tree,warm,cases,tags=tags)


if __name__=="__main__":
    unittest.main()
