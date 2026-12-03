"""Prompt-clock sensitivity using the warm anchor available on the slower clock."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent/"evaluation"
sys.path.insert(0,str(EVAL))
sys.path.insert(0,str(HERE.parent/"prototype"))
from calendar_base import calendar_panel, month_index
from anchor_head import AnchorHead


class PriorAnchor(AnchorHead):
    """Override only the ranking used to select the cut anchor."""
    def _commission(self):
        natural = self.original_scores.copy()
        assert int(np.argmax(np.round(natural,12))) == self.expected_prompt_anchor
        assert np.array_equal(natural, self.registered_prompt_scores)
        self.original_scores[self.delayed_anchor] = np.max(natural)+1.
        try:
            super()._commission()
        finally:
            self.original_scores[:] = natural
        self.commission_receipt["original_scores_at_cut"] = natural.tolist()
        assert self.anchor_id == self.delayed_anchor


def main():
    receipt = json.loads((EVAL/"execution_receipt.json").read_text())
    for name in ("panels.csv.gz","commission.json","domain.json"):
        with (EVAL/name).open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==receipt["sha256"][name]
    commission = json.loads((EVAL/"commission.json").read_text())
    anchors = {c:commission[c]["protected"]["anchor_id"] for c in ("delayed","prompt")}
    assert all(anchors[c]==int(np.argmax(np.round(commission[c]["protected"]["original_scores_at_cut"],12)))
               for c in anchors)
    assert commission["delayed"]["protected"]["arrived_warm_block_ids"] == list(range(71))
    pairs = [tuple(e[:2]) for e in json.loads((EVAL/"domain.json").read_text())["entries"][1::4]]
    modes = dict(protected="protected",repair="single",anchor="warm_anchor",fixed="warm_two")
    heads = {n:PriorAnchor(37,m,1,72,allowed_pairs=pairs) for n,m in modes.items()}
    for name,head in heads.items():
        head.delayed_anchor,head.expected_prompt_anchor = anchors["delayed"],anchors["prompt"]
        head.registered_prompt_scores=np.array(commission["prompt"][name]["original_scores_at_cut"])
    previous_labels = None
    records = []
    with gzip.open(EVAL/"panels.csv.gz","rt") as f:
        prompt = (r for r in csv.DictReader(f) if r["clock"]=="prompt")
        for t,group in itertools.groupby(prompt,key=lambda r:int(r["block"])):
            rows = list(group)
            if t:
                for head in heads.values():
                    head.release(t-1,previous_labels)
            month = rows[0]["month"]
            panel = calendar_panel(month_index(*map(int,month.split("-"))))
            assert [s.isoformat() for s in panel.stamps] == [r["timestamp"] for r in rows]
            q = np.array([float(r["p_base"]) for r in rows])
            issued = {n:m.issue(t,q,2*panel.bits-1) for n,m in heads.items()}
            previous_labels = np.array([int(r["y"]) if r["y"] else -1 for r in rows],dtype=np.int8)
            if t<72:
                continue
            valid=previous_labels>=0
            losses={}
            for name,response in issued.items():
                p=response.probabilities[valid]
                losses[name]=math.fsum(np.where(previous_labels[valid]==1,-np.log(p),-np.log1p(-p)))
            records.append(dict(month=month,valid=int(valid.sum()),losses=losses,
                                entries={n:list(x.served_ids) for n,x in issued.items()}))
    assert len(records)==24 and sum(v["valid"] for v in records)==15585
    result=json.loads((EVAL/"results.json").read_text())
    table={key:{arm:result["clocks"][key]["all"]["arms"][arm]["loss_nats"] for arm in modes}
           for key in ("delayed","prompt")}
    table["prompt_with_delayed_anchor"]={n:math.fsum(v["losses"][n] for v in records) for n in modes}
    delta={k:v["protected"]-v["repair"] for k,v in table.items()}
    sensitivity=dict(anchors=anchors,totals=table,protected_minus_repair=delta,
                     change_clock_with_delayed_anchor=delta["prompt_with_delayed_anchor"]-delta["delayed"],
                     change_anchor_on_prompt_clock=delta["prompt"]-delta["prompt_with_delayed_anchor"],
                     months=records,panel_sha256=receipt["sha256"]["panels.csv.gz"])
    (HERE/"clock_anchor.json").write_text(json.dumps(sensitivity,indent=2)+"\n")
    print({k:round(v,5) for k,v in delta.items()})


if __name__ == "__main__":
    main()
