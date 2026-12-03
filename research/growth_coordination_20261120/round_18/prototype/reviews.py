"""Attribute historical fit, each fresh stage, closure and actual service to the original review."""
import csv
import gzip
import json
from collections import defaultdict

import numpy as np

from scores import LAWS,MODES,OUT,SEEDS,WINDOWS,xent as entropy,write

GATED=("empty_h8","proposal")


class Export:
    def __init__(self,file):
        self.file=file;self.writer=None
    def add(self,row):
        if self.writer is None:
            self.writer=csv.DictWriter(self.file,fieldnames=list(row));self.writer.writeheader()
        self.writer.writerow(row)


def phase(t):
    if t<56:return "stable"
    return "early" if t<72 else "late"


def counters():
    return dict(reviews=0,rankings=0,history_valid_rows=0,historical_gain=0.,issued_shadows=0,
                used_shadows=0,discarded_shadows=0,valid_used=0,valid_discarded=0,
                fresh_gain=0.,fresh_expected_gain=0.,discarded_diagnostic_gain=0.,
                discarded_diagnostic_expected_gain=0.,upper=0,lower=0,horizon=0,terminal_censored=0,
                terminal_decisions=0,terminal_qualified=0,installed=0,fill=0,refit=0,swap=0,delete=0,
                nominee_matches_origin_target=0,installed_matching_origin_target=0,installed_false=0,service_cases=0,true_tuple_service_cases=0,
                completed_wait_blocks=0)


def main():
    rows=[]
    with (OUT/"reviews.csv").open("w",newline="") as decisions,(OUT/"stages.csv").open("w",newline="") as stages:
        reviews_out,stages_out=Export(decisions),Export(stages)
        for law in LAWS:
            with np.load(OUT/f"{law}.npz") as pack,gzip.open(OUT/f"{law}.jsonl.gz","rt") as log:
                for seed,line in zip(SEEDS,log,strict=True):
                    rec=json.loads(line);assert rec["seed"]==seed
                    get=lambda n:pack[f"seed_{seed}_{n}"]
                    target=get("true_residual_tuple_ids");truth=get("true_residual_coefficients");theta=get("true_probabilities")
                    y,valid=get("labels"),get("valid");counts=valid.sum(axis=1)
                    p=get("shadow_incumbent_probabilities");nom=get("shadow_probabilities")
                    state,coef=get("residual_tuple_ids"),get("residual_coefficients")
                    for ci,d in enumerate((2,1)):
                        cl=rec["clocks"][str(d)]["policies"]
                        for j,mode in enumerate(GATED):
                            mi=MODES.index(mode);path=cl[mode]
                            summaries={w:counters() for w in WINDOWS}
                            grouped=defaultdict(list)
                            for stage in path["progress"]:grouped[stage["origin"]].append(stage)
                            ranks={v["block_id"]:v for v in path["rankings"]}
                            for t,r in ranks.items():
                                for w,(lo,hi) in WINDOWS.items():
                                    if lo<=t<hi:summaries[w]["rankings"]+=1
                            installs=sorted(v["effective_issue_id"] for v in path["reviews"] if v["installed"])
                            for dec in path["reviews"]:
                                t=dec["origin"];r=ranks[t];panels=grouped.pop(t)
                                used=dis=nv=nd=0;real=expected=dr=de=0.
                                for e in panels:
                                    b=e["block_id"];mask=valid[b];ns=int(mask.sum())
                                    pp=p[ci,j,b];pt=nom[ci,j,b]
                                    achieved=float((entropy(pp,y[b])-entropy(pt,y[b]))[mask].sum())
                                    cond=float((entropy(pp,theta[b])-entropy(pt,theta[b]))[mask].sum())
                                    if e["used"]:
                                        assert abs(achieved-e["gain"])<1.e-9
                                        used+=1;nv+=ns;real+=achieved;expected+=cond
                                    else:
                                        assert e["discarded"] and e["gain"] is None
                                        dis+=1;nd+=ns;dr+=achieved;de+=cond
                                    stages_out.add(dict(law=law,seed=seed,delay=d,policy=mode,origin=t,
                                        issue=b,stage=e["shadow_index"],used=int(e["used"]),discarded=int(e["discarded"]),
                                        valid=ns,terminal=int(b+d>=216),
                                        stage_gain_used=e["gain"],cumulative_gain_used=e["cumulative_gain"],
                                        original_panel_observed_gain=achieved,original_panel_expected_gain=cond,
                                        incumbent_tuple=e["incumbent_id"],incumbent_coef=e["incumbent_coef"],
                                        nominee_tuple=e["nominee_id"],nominee_coef=e["nominee_coef"]))
                                assert used==dec["panels_used"] and nv==dec["cumulative_valid"]
                                assert abs(real-dec["cumulative_gain"])<1.e-9
                                assert dis==len(dec["discarded_issue_ids"]) and not (dec["terminal"] and dec["installed"])
                                gain=r["incumbent_loss"]-r["winner_loss"];row_n=r["history_valid_rows"]
                                effective=dec["effective_issue_id"]
                                if effective is None:
                                    end=None;den=correct=0;wrong=None
                                else:
                                    end=next((k for k in installs if k>effective),216)
                                    assert np.all(state[ci,mi,effective:end]==dec["nominee_id"])
                                    assert np.all(coef[ci,mi,effective:end]==dec["nominee_coef"])
                                    den=int(counts[effective:end].sum())
                                    correct=int(counts[effective:end]@((truth[effective:end]!=0)&(dec["nominee_id"]==target[effective:end])))
                                    wrong=int(dec["nominee_id"]!=0 and (dec["nominee_id"]!=target[effective] or not truth[effective]))
                                named=int(dec["nominee_id"]==target[t])
                                # Calendar time becomes virtual t+d at terminal even though there is no further service.
                                wait=dec["block_id"]+d-t
                                reviews_out.add(dict(law=law,seed=seed,delay=d,policy=mode,origin=t,origin_phase=phase(t),
                                    incumbent_tuple=dec["incumbent_id"],incumbent_coef=dec["incumbent_coef"],
                                    nominee_tuple=dec["nominee_id"],nominee_coef=dec["nominee_coef"],nominee_matches_origin_target=named,producing_tuple_on_origin=int(target[t]),
                                    producing_coef_on_origin=truth[t],historical_rows=row_n,historical_gain=gain,
                                    used_stages=used,discarded_stages=dis,used_valid=nv,discarded_valid=nd,
                                    cumulative_gain=dec["cumulative_gain"],fresh_expected_gain=expected,
                                    discarded_diagnostic_gain=dr,discarded_diagnostic_expected_gain=de,
                                    last_evidence_issue=dec["block_id"],decision_wait_blocks=wait,
                                    reason=dec["reason"],qualified=int(dec["qualified"]),installed=int(dec["installed"]),
                                    terminal=int(dec["terminal"]),action=dec["action"],effective_issue=effective,
                                    producing_coef_on_install=None if effective is None else truth[effective],
                                    false_on_install=wrong,service_end_exclusive=end,subsequent_installed_cases=den,
                                    subsequent_true_tuple_service_cases=correct))
                                vals=dict(reviews=1,history_valid_rows=row_n,historical_gain=gain,issued_shadows=used+dis,
                                          used_shadows=used,discarded_shadows=dis,valid_used=nv,valid_discarded=nd,
                                          fresh_gain=real,fresh_expected_gain=expected,discarded_diagnostic_gain=dr,
                                          discarded_diagnostic_expected_gain=de,terminal_decisions=int(dec["terminal"]),
                                          terminal_qualified=int(dec["terminal"] and dec["qualified"]),installed=int(dec["installed"]),
                                          nominee_matches_origin_target=named,installed_matching_origin_target=int(named and dec["installed"]),installed_false=wrong or 0,
                                          service_cases=den,true_tuple_service_cases=correct,completed_wait_blocks=wait)
                                vals[dec["reason"]]=1
                                if dec["action"]:vals[dec["action"]]=1
                                for w,(lo,hi) in WINDOWS.items():
                                    if lo<=t<hi:
                                        for k,v in vals.items():summaries[w][k]+=v
                            assert not grouped
                            for w,v in summaries.items():rows.append(dict(law=law,seed=seed,delay=d,policy=mode,window=w,**v))
    write("seed_reviews.csv",rows)
    print(len(rows),"windowed seed/gate rows including censored and zero-nomination trajectories")


if __name__=="__main__":main()
