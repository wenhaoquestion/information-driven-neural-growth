"""Only invented dates, lag counts and labels enter these native control fixtures."""
from datetime import datetime,timedelta
from pathlib import Path
import sys
import unittest

import controls
from controls import ARMS,FTRL,TABLE


def fixture():
    ftrl_type,table_type,_,_=controls.implementations()
    from benchmark import location_tags
    from features import feature_bits
    from cost_bank import warm_root
    ftrl=ftrl_type()
    table=table_type()
    warm,cases,tags,expected=[],[],[],[]
    for t in range(172):
        stamp=datetime(1991,1,1)+timedelta(hours=t if t<110 else t+24*124)
        work=stamp.weekday()<5
        previous=None if t%9==8 else (0,25,50,100,150,200,300,450)[t%9]
        bits=feature_bits(stamp,work,previous)
        key=location_tags(stamp,work,previous)
        tags.append(key)
        p=ftrl.forecast(key)
        tp,ticket=table.forecast(bits)
        y=int((5*t+2*stamp.hour)%11>6)
        if t<92:
            warm.append((0,p,bits,y))
        else:
            cases.append((stamp,p,bits,y,0,t-91))
            expected.append(tp)
        table.update(y,ticket)
        ftrl.update(key,p,y)
    tree=warm_root(45,[(p,x,y) for _,p,x,y in warm])
    return tree,warm,cases,tags,expected


class ControlsTest(unittest.TestCase):
    def test_native_paths_replay_each_time(self):
        tree,warm,cases,tags,original=fixture()
        issued,receipt,timing=controls.controls(tree,warm,cases,tags=iter(tags))
        self.assertEqual(list(issued[0]),list(ARMS))
        self.assertEqual([v[TABLE] for v in issued],original)
        self.assertEqual([v[FTRL] for v in issued],[v[1] for v in cases])
        self.assertEqual(receipt["identical_passes"],3)
        self.assertEqual(len({tuple(v["order"]) for v in timing["passes"]}),3)
        for arm in ARMS:
            self.assertEqual(receipt["final"][arm]["forecast_calls"],len(cases))
            self.assertEqual(receipt["final"][arm]["update_calls"],len(cases))
        for phase,n in (("warm",len(warm)),("final",len(cases))):
            t=receipt[phase][TABLE]
            self.assertEqual(t["cell_visits"],7*n)
            self.assertEqual(t["cell_visits"],t["prelabel_cell_hits"]+t["prelabel_unseen_cells"])
            self.assertEqual(sum(t["cell_visits_by_id"]),7*n)
            self.assertGreater(t["prelabel_cell_hits"],0)
            self.assertGreater(t["prelabel_unseen_cells"],0)
        self.assertEqual(receipt["final"][TABLE]["allocated_numeric_bytes"],25520)

    def test_ftrl_tags_preserve_original_daytype_and_missing(self):
        controls.implementations()
        from benchmark import location_tags
        from features import feature_bits
        for day in range(7):
            t=datetime(1991,8,5,23)+timedelta(days=day)
            for work in (True,False):
                for lag in (None,0,24,25,49,50,99,100,150,200,300,450,789):
                    self.assertEqual(controls.ftrl_tags(feature_bits(t,work,lag)),location_tags(t,work,lag))

    def test_detects_changed_source_clock(self):
        tree,warm,cases,tags,_=fixture()
        tags[0]=((99,),)
        with self.assertRaisesRegex(ValueError,"original FTRL tags"):
            controls.controls(tree,warm,cases,tags=tags)
        bad=list(warm)
        r,p,x,y=bad[3]
        bad[3]=(r,p+1e-4,x,y)
        with self.assertRaisesRegex(ValueError,"warm probability"):
            controls.controls(tree,bad,cases)


if __name__=="__main__":
    unittest.main()
