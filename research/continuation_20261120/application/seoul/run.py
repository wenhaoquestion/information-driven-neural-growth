"""Transfer Washington's fixed predictors to a chronological evaluation in Seoul."""
import argparse
import copy
import csv
from datetime import datetime, timedelta
import fcntl
import hashlib
import io
import json
import math
import os
from pathlib import Path
import resource
import sys
import tempfile
import time
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
APP = HERE.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(APP), str(APP/"residual")]
from benchmark import LOCK, OnlineLogistic, location_tags, logloss, np
from checkpoint import save_state, load_state
from features import FEATURE_NAMES, feature_bits
from model import GrowingBernoulliTree
from residual_tree import OFFSETS, ResidualTree, log_ratios, mixture_forecast

ARCHIVE = HERE/"data"/"seoul.zip"
SHA = "139e9908f0a3544bb222386855c9ce107e96467306bb8e4ce936aab59e7baac4"
N_WARM = 4380
ARMS = ("raw_tree","frozen_tree","ftrl","residual","global_offset")


class Scores:
    def __init__(self):
        self.n = self.ones = 0
        self.totals = {arm:[0.,0.,0] for arm in ARMS}

    def update(self,predictions,y):
        self.n += 1
        self.ones += y
        for name,p in predictions.items():
            a=self.totals[name]
            a[0] += logloss(p,y)
            a[1] += (p-y)**2
            a[2] += int((p>=.5)==bool(y))

    def summary(self):
        return {"n":self.n,"positive":self.ones,"negative":self.n-self.ones,"prevalence":self.ones/self.n,
                "arms":{k:dict(log_loss=v[0]/self.n,brier=v[1]/self.n,accuracy=v[2]/self.n)
                        for k,v in self.totals.items()}}


def run(archive, dest):
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==SHA
    dest.mkdir(exist_ok=True,parents=True)
    raw=GrowingBernoulliTree(len(FEATURE_NAMES),max_leaves=32,alpha=.05)
    res=ResidualTree(len(FEATURE_NAMES))
    logistic=OnlineLogistic()
    offset=np.zeros(len(OFFSETS))
    previous=None
    last_count=None
    frozen=None
    warm={}
    groups={"all":Scores()}
    splits={"raw_tree":[],"residual":[]}
    dates={}
    for_half={k:{"n":0,"positive":0,"previous_missing":0,"previous_450_or_higher":0}
              for k in ("warmup","scored")}
    with ZipFile(archive) as zf,zf.open("SeoulBikeData.csv") as source,\
         io.TextIOWrapper(source, encoding="latin-1",newline="") as stream,\
         (dest/"hourly.csv").open("w",newline="") as out:
        wr=csv.writer(out)
        wr.writerow(["timestamp","target","previous_count","working_day",
                     "raw_width_before","residual_width_before",*ARMS])
        for i,r in enumerate(csv.DictReader(stream),start=1):
            t=datetime.strptime(r["Date"]+" "+r["Hour"],"%d/%m/%Y %H")
            if previous and t <= previous:
                raise ValueError("Timestamp order violation")
            if r["Holiday"] not in {"No Holiday","Holiday"}:
                raise ValueError("Unknown public holiday encoding")
            working=(t.weekday()<5 and r["Holiday"]=="No Holiday")
            lag=last_count if previous and t-previous==timedelta(hours=1) else None
            bits=feature_bits(t,working,lag)
            tags=location_tags(t,working,lag)
            q=logistic.forecast(tags)
            visit=res.forecast(q,bits)
            if i==N_WARM+1:
                frozen=copy.deepcopy(raw)
                frozen.max_leaves=frozen.leaf_count
                warm={"raw_width":raw.leaf_count,"residual_width":res.leaves,"raw_work":raw.work,
                      "residual_side_updates":res.side_updates,"residual_edge_updates":res.edge_updates,
                      "logistic_active_updates":logistic.work}
            period="scored" if i>N_WARM else "warmup"
            if frozen is not None:
                preds=dict(raw_tree=raw.predict(bits), frozen_tree=frozen.predict(bits),
                           ftrl=q, residual=visit.prediction, global_offset=mixture_forecast(q,offset))
            # The current target is revealed after every scored forecast has been fixed.
            count=int(r["Rented Bike Count"])
            y=int(count>=200)
            obs=for_half[period]
            obs.setdefault("first",t.isoformat())
            obs["last"]=t.isoformat()
            obs["n"]+=1
            obs["positive"]+=y
            obs["previous_missing"]+=int(lag is None)
            obs["previous_450_or_higher"]+=int(lag is not None and lag>=450)
            if frozen is not None:
                wr.writerow([t.isoformat(),y,"" if lag is None else lag,int(working),raw.leaf_count,res.leaves,
                             *(format(preds[a],".17g") for a in ARMS)])
                groups["all"].update(preds,y)
                month=t.strftime("%Y-%m")
                groups.setdefault(month,Scores()).update(preds,y)
                frozen.update(bits,y)
            logistic.update(tags,q,y)
            offset+=log_ratios(q,y)
            raw.update(bits,y)
            res.update(visit,y)
            for name,events in (("raw_tree",raw.events),("residual",res.events)):
                if events and events[-1]["sample"]==i:
                    e=events[-1]
                    splits[name].append(dict(sample=i,timestamp=t.isoformat(),feature=FEATURE_NAMES[e["feature"]],
                                             depth=e["depth"],phase=period))
            if frozen is not None:
                dates[t.strftime("%Y-%m")]=[raw.leaf_count,res.leaves]
            previous,last_count=t,count
    assert raw.seen==res.seen==2*N_WARM and frozen.seen==raw.seen and frozen.leaf_count==warm["raw_width"]
    assert groups["all"].n==N_WARM and all(a["n"]==N_WARM for a in for_half.values())
    results={k:s.summary() for k,s in groups.items()}
    arms=results["all"]["arms"]
    result={"dataset":"Seoul Bike Sharing Demand (UCI 560)","source_sha256":SHA,"halves":for_half,
            "warmup_end":warm,"final_width":{"raw":raw.leaf_count,"residual":res.leaves,"frozen_raw":frozen.leaf_count},
            "primary_log_loss_differences":{"raw_minus_frozen":arms["raw_tree"]["log_loss"]-arms["frozen_tree"]["log_loss"],
                                           "residual_minus_ftrl":arms["residual"]["log_loss"]-arms["ftrl"]["log_loss"]},
            "groups":results,"end_month_width_raw_residual":dates,"events":splits,
            "scored_work":{"raw_candidates":raw.work-warm["raw_work"],
                           "residual_candidate_sides":res.side_updates-warm["residual_side_updates"],
                           "residual_deployed_edge_updates":res.edge_updates-warm["residual_edge_updates"],
                           "ftrl_active_coordinates":logistic.work-warm["logistic_active_updates"]}}
    state_path=dest/"state_2018.json"
    # Save the same online learner used in evaluation and bind its city and schema.
    with tempfile.TemporaryDirectory(dir=dest) as tmpdir:
        staged=Path(tmpdir)/"state.json"
        save_state(staged,res,logistic,offset,previous,last_count)
        state=json.loads(staged.read_text())
        state["metadata"]={"city":"Seoul","source":"Sathishkumar Veerappampalayam Easwaramoorthy (2020), Seoul Bike Sharing Demand",
                           "source_url":"https://doi.org/10.24432/C5F62R","license":"CC BY 4.0","source_sha256":SHA,
                           "target_rentals":200,"feature_names":list(FEATURE_NAMES)}
        staged.write_text(json.dumps(state,allow_nan=False,separators=(",",":")))
        restored,restored_ftrl,weights,end_stamp,end_count=load_state(staged,OnlineLogistic)
        assert restored.seen==res.seen and restored.leaves==res.leaves
        assert end_stamp==previous.isoformat() and end_count==last_count
        assert np.array_equal(weights,offset)
        next_hour=previous+timedelta(hours=1)
        example_tags=location_tags(next_hour,False,last_count)
        example_bits=feature_bits(next_hour,False,last_count)
        orig_base=logistic.forecast(example_tags)
        assert restored_ftrl.forecast(example_tags)==orig_base
        assert restored.forecast(orig_base,example_bits).prediction==res.forecast(orig_base,example_bits).prediction
        os.replace(staged,state_path)
    (dest/"metrics.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out",type=Path,default=HERE)
    ap.add_argument("--archive",type=Path,default=ARCHIVE)
    args=ap.parse_args()
    lease=LOCK.open("rb") if LOCK.exists() else (Path(tempfile.gettempdir())/"growing-bike-benchmark.lock").open("a+b")
    with lease as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        tick=time.perf_counter()
        result=run(args.archive,args.out)
        elapsed=time.perf_counter()-tick
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1024**2 if sys.platform=="darwin" else 1024)
    files={"design":HERE/"DESIGN.md","seoul_runner":Path(__file__),"ftrl":APP/"benchmark.py","features":APP/"features.py",
           "raw":APP/"model.py","residual":APP/"residual"/"residual_tree.py","snapshot":APP/"residual"/"checkpoint.py"}
    receipt={"seconds":elapsed,"peak_rss_mib":peak,"python":sys.version.split()[0],"numpy":np.__version__,
             "sha256":{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in files.items()}}
    (args.out/"run_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(result["primary_log_loss_differences"]))


if __name__=="__main__":
    main()
