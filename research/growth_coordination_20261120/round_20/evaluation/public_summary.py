"""Reproduce the short public interpretation using the registered outcome and structural receipts."""
import argparse
import csv
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def make(d):
    r=json.loads((d/"results.json").read_bytes())
    def grp(s,c):
        return r["scenarios"][s]["clocks"][c]["all"]
    p=grp("masked","delayed")
    pair=p["comparisons"]["obs_minus_complete"];sch=pair["schedules"]["exclusive"]
    native=p["availability"]["by_direction"];n=native["northbound"];south=native["southbound"]
    bank=p["comparisons"]["obs_minus_bank_obs"];pooled=p["comparisons"]["obs_minus_pooled"]
    early=[m for m,y in r["scenarios"]["masked"]["clocks"]["delayed"]["months"].items()
           if y["comparisons"]["obs_minus_complete"]["schedules"]["exclusive"]["upper"]>0]
    fq=p["arms"]["fit_obs"]["supplied_loss"]["loss_nats"];cq=p["arms"]["complete"]["supplied_loss"]["loss_nats"]
    assert fq==cq and p["complete_pairs"]==0
    assert south["assessment_known"]==0 and n["assessment_busy"]==0
    def bounds(q):
        return f"[{q['lower']}, {q['upper']}]"
    rows=[]
    for scenario in ("masked","natural"):
        for c in ("delayed","prompt"):
            g=grp(scenario,c);pair2=g["comparisons"]["obs_minus_complete"];root=g["comparisons"]["obs_minus_root_obs"]
            rows.append("| "+ " | ".join(map(str,(scenario,c,bounds(pair2["schedules"]["exclusive"]),f"{pair2['supplied_loss']['loss_nats']:+.2f}",
                f"{root['supplied_loss']['loss_nats']:+.2f}",bounds(root["schedules"]["exclusive"]))))+" |")
    with (d/"split_parent.csv").open(newline="") as f:
        split=list(csv.DictReader(f))
    actual=[z for z in split if z["arm"]=="obs" and z["source"]=="confirmed" and z["first_service_month"]]
    assert len(actual)==5 and all(float(z["confirmation_gain_vs_parent"])<0 and float(z["gain_vs_parent"])<0 for z in actual)
    text=["# What the pedestrian counters established","",
      f"The archive supplied {n['assessment_known']:,} northern readings in {p['intended_hours']:,} target hours. All were below the busy threshold, including {n['recorded_zero']:,} readings of exactly zero. The southern counter supplied no usable reading. "
      f"The administrative outage hid {n['withheld_known']:,} otherwise known northbound readings and left {n['supplied_known']:,} available to the masked learner. [Source coverage](source/README.md)","",
      f"The primary pair each chose {p['budget']} shifts. Under masked, delayed feedback, their sharp difference in exclusive events was **{bounds(sch)} hits**, and no complete observed pair supplies a realized difference. "
      f"The schedules reversed direction on {sch['opposite_on_shared']} shared hours and each selected {sch['first_only_hours']} hours absent from the other plan. The observed-reading tree added {sch['by_direction']['southbound']['first_only_slot']} southbound slots and retained every southbound slot chosen by the complete-only tree. Northbound changes contribute zero under every admissible completion. May through August contributed the entire possible gain. "
      "Completing every naturally unknown reading as quiet gives equal coverage. Other completions give more south-only events on the observed-reading tree’s shifts. "
      "The original ordinary-busy schedules had equal coverage under every compatible completion. [Monthly schedules and paired bounds](shift_contrasts.csv)","",
      "### Which model changes helped?","",
      "| Telemetry | Feedback | Observed tree minus complete tree, full exclusive hits | Same pair, supplied Δ nats | Observed tree minus observed root, supplied Δ nats | Tree minus root, full exclusive hits |",
      "| --- | --- | ---: | ---: | ---: | ---: |",*rows,"",
      f"The masked delayed tree saved {-pair['supplied_loss']['loss_nats']:.2f} nats against complete-only growth on the {n['supplied_known']:,} supplied readings. "
      f"The fixed observed-reading stump bank nevertheless saved a further {bank['supplied_loss']['loss_nats']:.2f} nats against that tree. The tree’s exclusive coverage difference against the bank was {bounds(bank['schedules']['exclusive'])}. "
      f"The pooled calendar saved {pooled['supplied_loss']['loss_nats']:.2f} nats against the tree here and had the lowest supplied-reading loss on all four branches. "
      "Changing the fitting objective alone left the complete-gated partial-fit tree on the same served path as the complete-only tree. With prompt feedback the observed-reading root also improved on its growing counterpart in supplied-reading loss. [Raw score comparisons](coarsened_scores.csv)","",
      "Using the same naturally archived readings to score both paths isolates the effect of suppressing telemetry. "
      f"The masked observed-reading tree lost {r['telemetry']['clocks']['delayed']['all']['arms']['obs']['common_coarsened_loss']['natural']['loss_nats']:.2f} nats under delayed release and "
      f"{r['telemetry']['clocks']['prompt']['all']['arms']['obs']['common_coarsened_loss']['natural']['loss_nats']:.2f} under prompt release. "
      "The complete-only tree issued identical probabilities across scenarios on both clocks. [All same-policy telemetry comparisons](telemetry.csv)","",
      "Every accepted split from the fully observed-reading tree lost against its separately fitted unsplit parent on both its used confirmation releases and the first served issue. "
      "The gate compared the proposed split with its actual incumbent. Recalibrating that incumbent could therefore explain the gate’s positive evidence. "
      "[Matched split and parent comparisons](split_parent.csv) · [Full 15-policy results and costs](RESULTS.md)","",
      "Rebuild this interpretation with `python3 -B research/growth_coordination_20261120/round_20/evaluation/public_summary.py` after the outcome and split receipts exist."]
    assert early==[f"2026-{i:02d}" for i in range(5,9)] and len(split)>0
    (d/"FINDINGS.md").write_text("\n".join(text)+"\n")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument("--directory",type=Path,default=HERE);make(arg.parse_args().directory)
