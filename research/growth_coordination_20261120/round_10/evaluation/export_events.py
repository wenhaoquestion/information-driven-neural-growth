"""Join every Seattle admission to its preceding nomination, confirmation and exact rank."""
import argparse
import csv
import json
from pathlib import Path


def export(directory):
    results=json.loads((directory/"results.json").read_bytes())
    fields=("policy","route","pair_id","feature_i","feature_j","nominated_after_local_visit",
            "confirm_from_local_visit","confirm_through_local_visit","confirm_labels","log_E5",
            "admitted_at","rank_before","rank_after","subsequent_route_visits","first_zero_weight_use",
            "first_nonzero_update","first_material_probability_change","first_material_delta_probability",
            "post_admission_included_minus_zeroed_loss_nats")
    with (directory/"admissions.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator="\n")
        writer.writeheader()
        for a,policy in results["policies"].items():
            ranks=results["route_grid_rank"][a]
            terms={(int(r),tuple(t["pair"])):t for r,v in ranks["routes"].items() for t in v["terms"]}
            nomin={(v["route"],v["pair_id"],v["after_local_visit"]):v for v in policy["nominations"]}
            tests={(v["route"],v["case"]):v for v in policy["tests"] if v["status"]=="admit"}
            assert len(terms)==len(tests)==len(policy["admissions"])
            for e in policy["admissions"]:
                r=e["route"]
                i,j=e["pair"]
                term=terms[r,(i,j)]
                test=tests[r,e["case"]]
                local=test["start_local_visit"]
                choice=nomin[r,e["pair_id"],local-1]
                assert test["age"]==64 and choice["first_confirming_local_visit"]==local
                stamp=lambda key:e[key]["timestamp"] if e[key] else ""
                first=e["first_material_influence"]
                values=(a,r,e["pair_id"],i,j,local-1,local,e["local_visit"],test["age"],test["log_e5"],
                        e["timestamp"],term["rank_before"],term["rank_after"],e["subsequent_visits"],
                        stamp("first_served"),stamp("first_update"),stamp("first_material_influence"),
                        first["delta_probability"] if first else "",e["same_state_ablated_loss_difference_nats"])
                writer.writerow(dict(zip(fields,values,strict=True)))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    export(parser.parse_args().directory)
