"""Export seed-level attribution and plot the gap to the fixed one-step bank."""

import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from audit import HERE, Reference, inputs


def main():
    sections = json.loads((HERE / "results.json").read_text())["conditions"]
    table = []
    for condition, section in sections.items():
        for record in section["seeds"]:
            row = {"condition": condition, "seed": record["seed"]}
            row.update({a + "_total_nats": v for a, v in record["loss"].items()})
            for rid, route in record["routes"].items():
                row[f"leaf_{rid}_hard_minus_fixed_nats"] = route["hard_minus_fixed_nats"]
                row[f"leaf_{rid}_visits"] = route["visits"]
            row.update(record["attribution"])
            for key in ("postcut_promotions", "distinct_deployment_leaves_promoted",
                        "nested_postcut_promotions", "local_bank_visits"):
                row[key] = record["cost"][key]
            table.append(row)
    with (HERE / "attribution.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=table[0])
        writer.writeheader()
        writer.writerows(table)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.55))
    fig.subplots_adjust(left=.085, right=.98, top=.77, bottom=.24, wspace=.23)
    styles = {"local": ("Local bank growth", "#00796f", "-"),
              "joint": ("Eight fixed cells", "#9f5228", "--")}
    for ax, condition in zip(axes, ("nested", "one_step")):
        differences = {a: [] for a in styles}
        for record in sections[condition]["seeds"]:
            model = Reference(*inputs(record["seed"], condition), warm=288)
            model.discover()
            paths, _ = model.paths()
            paths["joint"] = model.joint_cell_loss()
            for arm in styles:
                gap = paths[arm] - paths["fixed"]
                expected = record["loss"][arm] - record["loss"]["fixed"]
                assert abs(gap[-1] - expected) < 1e-7
                differences[arm].append(gap)
        ax.axhline(0, color="#858e92", lw=1)
        for arm, (label, color, style) in styles.items():
            ax.plot(np.mean(differences[arm], axis=0), color=color, ls=style, lw=2.3, label=label)
        ax.set_title("Nested interaction" if condition == "nested" else "One-step interaction", loc="left")
        ax.set_xlabel("Scored visits")
        ax.set_xlim(0, 4096)
        ax.set_xticks([0, 1024, 2048, 3072, 4096])
        ax.grid(axis="y", color="#e0e4e6", lw=.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#96a3a9")
    axes[0].set_ylabel("Cumulative difference (nats)")
    fig.suptitle("Cumulative loss relative to the fixed one-step bank",
                 x=.085, y=.985, ha="left", fontsize=17, fontweight="bold", color="#172c36")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.074, .92),
               frameon=False, ncol=2)
    fig.text(.085, .05, "Mean of 24 paired seeds. Values below zero improve on the fixed bank. "
             "Vertical scales differ.", fontsize=9.5, color="#465960")
    fig.savefig(HERE / "loss_paths.png", dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
