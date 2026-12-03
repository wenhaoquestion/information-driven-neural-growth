"""Export a route-level lookup and plot every scored prefix from audited counts."""

import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from verify import CONDITIONS, HERE, PULSE, WARM, reference_losses, split_history, stream


def route_row(condition, result):
    row = {"condition": condition, "seed": result["seed"],
           "persistent_route_in_mixed": result["persistent_route_in_mixed"]}
    for a, data in result["routes"].items():
        row[f"route_{a}_visits"] = data["visits"]
        row[f"route_{a}_hard_minus_frozen_nats"] = data["hard_minus_frozen_nats"]
        row[f"route_{a}_log_hard_over_frozen"] = data["log_hard_over_frozen"]
        event = next((e for e in result["events"] if e["address"] == a), None)
        row[f"route_{a}_promotion_scored_visit"] = event["deployment_visit"] if event else None
    costs = result["cost"]
    row.update(postcut_promotions=costs["postcut_promotions"],
               distinct_deployment_leaves_promoted=costs["forked_deployment_leaves"],
               nested_postcut_promotions=result["nested_postcut_promotions"])
    loss = result["loss_sum"]["all"]
    for arm, value in loss.items():
        row[arm + "_total_nats"] = value
    row["local_minus_global_nats"] = loss["local"] - loss["global"]
    return row


def main():
    sections = json.loads((HERE / "results.json").read_text())["conditions"]
    table = [route_row(c, r) for c in CONDITIONS for r in sections[c]["seeds"]]
    with (HERE / "routes.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=table[0])
        writer.writeheader()
        writer.writerows(table)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    fig.subplots_adjust(left=.09, right=.97, top=.79, bottom=.22)
    colors = {"mixed": "#06756e", "persistent": "#53627e", "transient": "#b25c24"}
    labels = {"mixed": "One persists", "persistent": "Both persist", "transient": "Both disappear"}
    styles = {"mixed": "-", "persistent": "--", "transient": ":"}
    for condition in CONDITIONS:
        paths = []
        for row in sections[condition]["seeds"]:
            bits, y = stream(row["seed"], condition)
            events = split_history(bits, y, cap=32, alpha=.05)
            curves, _ = reference_losses(bits, y, events, WARM)
            delta = curves["local"] - curves["global"]
            totals = row["loss_sum"]["all"]
            assert abs(delta[-1] - (totals["local"] - totals["global"])) < 1e-7
            paths.append(delta)
        ax.plot(np.mean(paths, axis=0), color=colors[condition], label=labels[condition],
                ls=styles[condition], lw=2.4)
    ax.axhline(0, lw=1, color="#829097", zorder=0)
    ax.axvline(PULSE, color="#606e75", ls=":", lw=1)
    ax.annotate("Regimes diverge", (PULSE, 0), xycoords=("data", "axes fraction"),
                xytext=(5, 8), textcoords="offset points", fontsize=9, color="#4b5961")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#9aa8ad")
    ax.grid(axis="y", color="#dfe5e7", lw=.7)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 4800)
    ax.set_xticks(np.arange(0, 4801, 800))
    ax.set_xlabel("Scored visits")
    ax.set_ylabel("Local minus global (nats)")
    fig.suptitle("Cumulative loss of local versus global weighting", x=.09, y=.98,
                 ha="left", fontsize=17, fontweight="bold", color="#172c36")
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, ncol=3,
               loc="upper left", bbox_to_anchor=(.077, .91))
    fig.text(.09, .045, "Mean of 40 matched seeds. Values below zero favor local weighting.",
             fontsize=10, color="#465960")
    fig.savefig(HERE / "prefix_losses.png", dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
