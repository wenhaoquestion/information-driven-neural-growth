"""Render paper tables and compact CSV views of the native study ledger."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE/"results"
TITLE = {"parity18":"Strong pair", "parity075":"Weak pair", "two_edges":"Two pairs",
         "linear18":"Linear change", "stationary":"Stationary"}


def write_csv(name, rows):
    with (OUT/name).open("w", newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(columns, rows):
    return "\n".join("| "+" | ".join(map(str,row))+" |" for row in [columns,["---"]*len(columns),*rows])


def pair_string(interval):
    lo,hi = interval["approx_95"]
    return f'{interval["mean"]:+.1f} [{lo:+.1f}, {hi:+.1f}]'


def main():
    data=json.loads((OUT/"controlled.json").read_text())
    groups=data["conditions"]
    modes=data["policies"]
    search=data["search_policies"]
    bylaw={l:g["summary"] for l,g in groups.items()}
    outcomes,discoveries,actions=[],[],[]
    for law,g in groups.items():
        for seed in g["seeds"]:
            for arm,r in seed["policies"].items():
                acq=seed["search"][arm]["acquisition"] if arm in search else None
                timing=seed["timing"][arm]
                outcomes.append(dict(law=law,seed=seed["seed"],policy=arm,loss_nats=r["loss"]["all"],
                    pre_nats=r["loss"]["pre"],post_nats=r["loss"]["post"],admissions=len(acq["admissions"]) if acq else None,
                    false_fills=len(acq["false_fills"]) if acq else None,capacity_visit=acq["capacity_visit"] if acq else None,
                    partial_probe_labels=acq["partial_age"] if acq else None,peak_array_bytes=r["work"]["peak_state_array_bytes"],
                    **timing))
                if acq:
                    for edge,e in acq["edges"].items():
                        discoveries.append(dict(law=law,seed=seed["seed"],policy=arm,edge=edge,i=e["pair"][0],j=e["pair"][1],
                            first_attempt=e["attempted"],first_post_attempt=e["attempted_post"],first_fresh_start=e["first_fresh_start"],
                            first_fresh_full_close=e["first_fresh_full_close"],admitted=e["admitted"],admitted_post=e["admitted_post"],
                            first_nonzero_post=e["first_nonzero_post"],nonzero_delay=e["nonzero_delay"],
                            attempt_censored=e["attempt_censored"],admission_censored=e["admission_censored"],
                            influence_censored=e["influence_censored"],capacity_limited_miss=e["capacity_limited_miss"],
                            horizon=acq["right_censor_visit"]))
                for period,records in r["alarms"].items():
                    for threshold,counts in records.items():
                        actions.append(dict(law=law,seed=seed["seed"],policy=arm,period=period,threshold=threshold,**counts))
    write_csv("seed_outcomes.csv",outcomes)
    write_csv("seed_discoveries.csv",discoveries)
    write_csv("seed_actions.csv",actions)
    text=["# Controlled study tables",
          "Each law has 24 independent paired seeds with 12,288 scored visits each. Losses are in natural-log units. Each reported interval is the mean paired difference ± 1.96 sample standard errors, unadjusted across contrasts.",
          "## Absolute loss",
          markdown_table(["Policy",*[TITLE[l] for l in groups]],[[m,*[f'{b["policies"][m]["loss"]["all"]["mean"]:.2f}' for b in bylaw.values()]] for m in modes]),
          "Each entry is mean total loss per seed. Each of the ten policies saw identical inputs, event times and labels within a seed.",
          "## Paired loss",
          markdown_table(["First minus second",*[TITLE[l] for l in groups]],
              [[k.replace("_minus_"," − "),*[pair_string(b["contrasts"][k]["all"]["loss"]) for b in bylaw.values()]]
               for k in next(iter(bylaw.values()))["contrasts"]]),
          "Intervals use the 24 seed totals within a law. The JSON includes every paired difference and the pre-onset and post-onset splits.",
          "## Discovery, misses and false fills",
          "Denominators are 24 streams in every cell. Post-onset admission counts require that the matching admission closed on or after onset. Trained use counts the first scored visit on or after onset that served the target with a nonzero coefficient, including a chance admission before onset. For the two-pair law, complete trained use requires both edges. Median delay includes only streams with complete trained use. Unreached seeds remain censored at the last observed visit."]
    rows=[]
    for law,b in bylaw.items():
        for m in search:
            s=b["search"][m]
            a=s["order"]["first_nonzero_post"]["all_visit"]
            obs=a["observed"]
            median=a["median_observed"]
            nedge=bool(s["edges"])
            cell=lambda key:s["edges"][key]["admitted_post"]["observed"] if key in s["edges"] else "—"
            rows.append([TITLE[law],m,cell("AB"),cell("CD"),obs if nedge else "—",24-obs if nedge else "—",
                         f'{median-data["onset"]:g}' if nedge and median is not None else "—",
                         f'{s["total_false_fills"]}/{s["total_admissions"]}',
                         f'{s["partial_windows"]}/{s["total_partial_labels"]}'])
    text.append(markdown_table(["Law","Policy","AB admitted","CD admitted","All used","Censored","Median delay","False / all fills","Partial probes / labels"],rows))
    text+=["## Issued alarms",
           "Each law pools 294,912 issued forecasts per policy. Counts below are for compressed and inherited lex64. The paired switches give their upward and downward crossings. Positive and negative events are observed outcomes. The seed-level CSV contains each arm, period, action threshold and complete confusion matrix."]
    rows=[]
    for law,b in bylaw.items():
        for thr in ("0.20","0.50","0.80"):
            ca=b["policies"]["compressed"]["alarms"]["all"][thr]
            la=b["policies"]["lex64"]["alarms"]["all"][thr]
            cc=b["contrasts"]["compressed_minus_lex64"]["all"]["alarm_crossings"][thr]
            rows.append([TITLE[law],thr,ca["visits"],ca["events"],ca["alarms"],la["alarms"],cc["up"],cc["down"],
                        ca["false_alarms"],ca["misses"]])
    text.append(markdown_table(["Law","Threshold","Visits","Events","Compressed alarms","Lex64 alarms","Up","Down","Compressed false alarms","Compressed misses"],rows))
    (OUT/"tables.md").write_text("\n\n".join(text)+"\n")


if __name__=="__main__":
    main()
