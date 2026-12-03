"""Plot cumulative detections with every registered path in the denominator."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


HERE = Path(__file__).resolve().parent
STYLES = {"lifetime": ("Lifetime", "#535f80", "--"),
          "reset_once": ("Reset once", "#b2561d", ":"),
          "epoch": ("Recurring epochs", "#00766c", "-")}


def main():
    data = json.loads((HERE / "results.json").read_text())
    horizon = data["scored"] - data["onset"] + 1
    pulse = data["pulse_end_inclusive"] - data["onset"] + 1
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.8), sharex=True, sharey=True)
    fig.subplots_adjust(left=.10, right=.97, bottom=.18, top=.81, wspace=.13, hspace=.3)
    for row, (age, section) in enumerate(data["warm_ages"].items()):
        for col, condition in enumerate(("sustained", "transient")):
            ax = axes[row, col]
            runs = section["conditions"][condition]["seeds"]
            ax.set_title(f"{condition.capitalize()} interaction   ·   {int(age):,} warm labels",
                         fontsize=11, loc="left")
            if condition == "transient":
                ax.axvline(pulse, ls=":", lw=1, color="#68757b")
                ax.annotate("Signal ends", (pulse, .53), xycoords=("data", "axes fraction"),
                            xytext=(4, 3), textcoords="offset points", fontsize=8)
            for mode, (label, color, ls) in STYLES.items():
                hits = sorted(event["delay_or_none"] for run in runs for event in run["modes"][mode]["events"]
                              if event["delay_or_none"] is not None)
                ax.step([0, *hits, horizon], [0, *[i / len(runs) for i in range(1, len(hits)+1)],
                                              len(hits) / len(runs)],
                        where="post", color=color, ls=ls, label=label, lw=2)
            ax.spines[["top", "right"]].set_visible(False)
            ax.spines[["bottom", "left"]].set_color("#8d9a9f")
            ax.set_axisbelow(True)
            ax.grid(axis="y", lw=.7, color="#dfe5e7")
            ax.set_xlim(0, horizon)
            ax.set_ylim(-.04, 1.07)
            ax.set_xticks([0, 500, 1000, 1500, 2000])
            ax.set_yticks([0, .5, 1])
            ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))
            if col == 0:
                ax.set_ylabel("Detected")
            if row == 1:
                ax.set_xlabel("Visits since onset")
    fig.suptitle("How long each detector took to open a split", x=.10, y=.982, ha="left",
                 fontsize=18, fontweight="bold", color="#172c36")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), frameon=False, ncol=3, loc="upper left",
               bbox_to_anchor=(.086, .925))
    fig.text(.10, .042, "Each curve includes all 24 seeds. The horizon ends 2,171 visits after onset.",
             fontsize=9, color="#465960")
    fig.savefig(HERE / "detection.png", dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
