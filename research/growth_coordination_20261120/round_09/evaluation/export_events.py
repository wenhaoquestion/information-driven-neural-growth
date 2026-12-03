"""Join every admitted coefficient to its exact incremental rank and observed influence."""
import argparse
import csv
import json
from pathlib import Path


def write_table(directory):
    source=json.loads((directory/"results.json").read_bytes())
    path=directory/"admissions.csv"
    with path.open("w",newline="") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(("stream","policy","route","pair_id","feature_i","feature_j","timestamp","deployment_row",
                         "local_visit","terminal_log_E5","rank_before","rank_after","subsequent_visits",
                         "first_later_served","first_coefficient_update","first_exact_probability_effect",
                         "first_probability_effect_at_least_1e-12","first_material_delta_probability",
                         "same_state_term_included_minus_ablated_nats"))
        for stream,s in source["streams"].items():
            for arm,policy in s["policies"].items():
                ranks=s["route_grid_rank"][arm]
                terms={(r,tuple(t["pair"])):t for r,rr in ranks["routes"].items() for t in rr["terms"]}
                assert len(terms)==ranks["roster_terms"]==len(policy["admissions"])
                for e in policy["admissions"]:
                    i,j=e["pair"]
                    term=terms[str(e["route"]),(i,j)]
                    first=lambda k:e[k]["timestamp"] if e[k] else ""
                    delta=e["first_material_influence"]
                    writer.writerow((stream,arm,e["route"],e["pair_id"],i,j,e["timestamp"],e["case"],e["local_visit"],
                            e["log_e5"],term["rank_before"],term["rank_after"],e["subsequent_visits"],
                            first("first_served"),first("first_update"),first("first_exact_influence"),
                            first("first_material_influence"),delta["delta_probability"] if delta else "",
                            e["same_state_ablated_loss_difference_nats"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    write_table(parser.parse_args().directory)
