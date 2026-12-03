"""Portable state and prequential forecasts of a tree of calibrated local experts."""
from datetime import datetime, timedelta
import json
import math
import os
from pathlib import Path
import tempfile

from benchmark import OnlineLogistic, location_tags
from features import FEATURE_NAMES, feature_bits
from branch import CalibratedGrowth, Leaf, np


class DemandModel:
    def __init__(self):
        self.base = OnlineLogistic()
        self.tree = CalibratedGrowth(len(FEATURE_NAMES))
        self.log_model_odds = 0.0
        self.last_stamp = None
        self.last_count = None

    def predict(self, timestamp, workingday, previous_count=None, *, explain=False):
        if self.last_stamp is not None and timestamp <= self.last_stamp:
            raise ValueError("forecast must follow the last observed hour")
        if previous_count is None and self.last_stamp is not None:
            if timestamp-self.last_stamp == timedelta(hours=1):
                previous_count = self.last_count
        bits = feature_bits(timestamp,workingday,previous_count)
        base = self.base.forecast(location_tags(timestamp,workingday,previous_count))
        path = [] if explain else None
        adaptive,leaf = self.tree.forecast(base,bits,path)
        weight = math.exp(-float(np.logaddexp(0.,-self.log_model_odds)))
        served = weight*adaptive + (1-weight)*base
        forecast = {"timestamp":timestamp.isoformat(),"target_rentals":200,"base":base,
                "adaptive":adaptive,"guarded":served,"adaptive_weight":weight,
                "leaf":leaf,"leaves":1+len(self.tree.events),"previous_count":previous_count}
        if explain:
            forecast["path"] = [{"predicate": FEATURE_NAMES[j], "value": side} for j, side in path]
        return forecast

    def learn(self, timestamp, workingday, count, previous_count=None):
        if count < 0:
            raise ValueError("actual count must be nonnegative")
        f = self.predict(timestamp,workingday,previous_count)
        lag = f["previous_count"]
        y = int(count >= 200)
        bits = feature_bits(timestamp,workingday,lag)
        tags = location_tags(timestamp,workingday,lag)
        if y:
            self.log_model_odds += math.log(f["adaptive"])-math.log(f["base"])
        else:
            self.log_model_odds += math.log1p(-f["adaptive"])-math.log1p(-f["base"])
        self.base.update(tags,f["base"],y)
        self.tree.update(f["base"],bits,y,f["leaf"])
        if self.tree.events and self.tree.events[-1]["sample"] == self.tree.seen:
            event = self.tree.events[-1]
            event.update(date=timestamp.isoformat(), name=FEATURE_NAMES[event["feature"]])
        self.last_stamp,self.last_count = timestamp,count
        return f

    def save(self, path):
        node_states = []
        for node in self.tree.nodes:
            if isinstance(node,tuple):
                node_states.append({"split":node[0],"left_child":node[1]})
            else:
                node_states.append({k:v.tolist() if isinstance(v,np.ndarray) else v
                                    for k,v in vars(node).items()})
        state = {"format":"bike-calibrated-growth-v1","features":list(FEATURE_NAMES),
                 "target":200,"cap":self.tree.cap,"alpha":self.tree.alpha,
                 "ftrl":[[k,v] for k,v in self.base.state.items()],"work":self.base.work,
                 "snapshot_at":self.last_stamp.isoformat() if self.last_stamp else None,
                 "last_count":self.last_count,"log_model_odds":self.log_model_odds,
                 "events":self.tree.events,"seen":self.tree.seen,"nodes":node_states}
        target = Path(path)
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w",dir=target.parent,delete=False) as out:
            tmp = Path(out.name)
            try:
                json.dump(state,out,allow_nan=False,separators=(",",":"))
                out.flush()
                os.fsync(out.fileno())
            except BaseException:
                tmp.unlink(missing_ok=True)
                raise
        try:
            os.replace(tmp,target)
        finally:
            tmp.unlink(missing_ok=True)

    @classmethod
    def load(cls,path):
        doc = json.loads(Path(path).read_text())
        if (doc.get("format")!="bike-calibrated-growth-v1" or
                doc.get("features")!=list(FEATURE_NAMES) or doc.get("target")!=200):
            raise ValueError("unsupported model version or feature schema")
        obj = cls()
        obj.base.state = {tuple(k):tuple(v) for k,v in doc["ftrl"]}
        obj.base.work = doc["work"]
        obj.tree = CalibratedGrowth(len(FEATURE_NAMES),doc["cap"],doc["alpha"])
        obj.tree.nodes = []
        for entry in doc["nodes"]:
            if "split" in entry:
                node = (entry["split"],entry["left_child"])
            else:
                node = Leaf(entry["depth"],np.array(entry["weights"]),np.array(entry["searches"]),
                            np.array(entry["branch_counts"],dtype=int),np.array(entry["null_grid"]),
                            entry["visits"])
            obj.tree.nodes.append(node)
        obj.tree.events,obj.tree.seen = doc["events"],doc["seen"]
        obj.log_model_odds = doc["log_model_odds"]
        obj.last_stamp = datetime.fromisoformat(doc["snapshot_at"]) if doc["snapshot_at"] else None
        obj.last_count = doc["last_count"]
        return obj
