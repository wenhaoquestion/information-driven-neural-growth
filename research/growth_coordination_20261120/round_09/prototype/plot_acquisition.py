"""Plot all registered seeds, leaving unresolved acquisitions below the final total."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np


HERE = Path(__file__).resolve().parent


def main():
    results = json.loads((HERE / "results.json").read_text())
    horizon = 12288-2049
    fig, axes = plt.subplots(1, 3, sharex=True, sharey=True, figsize=(11.8, 4.9))
    fig.subplots_adjust(left=.078, right=.97, bottom=.24, top=.69, wspace=.14)
    fig.text(.055, .9, "When did the true interaction first affect a forecast?", fontsize=19,
             weight="bold", color="#1a3441")
    fig.text(.057, .805, "Each point counts how many of the 24 seeds had a nonzero coefficient for the true pair by that visit.",
             fontsize=11, color="#39525e")
    for ax, (case, title) in zip(axes, (("parity18", "Strong interaction (+1.8)"),
                                        ("parity075", "Weaker interaction (+0.75)"),
                                        ("parity035_diagnostic", "Diagnostic (+0.35)")), strict=True):
        rows = results["conditions"][case]["seeds"]
        assert len(rows) == 24
        for mode, color, label, linestyle in (("fixed64", "#94652a", "Fixed 64 visits", "--"),
                                               ("early", "#116a79", "Early rejection", "-")):
            delays = [r["search"][mode]["acquisition"]["first_actual_post_onset_nonzero_delay"] for r in rows]
            observed = sorted(d for d in delays if d is not None)
            times = [0, *observed, horizon]
            counts = [0, *range(1,len(observed)+1), len(observed)]
            ax.step(times, counts, where="post", color=color, linestyle=linestyle, linewidth=2.2, label=label)
            ax.plot(horizon, counts[-1], "o", ms=3.5, color=color, clip_on=False)
        ax.set_title(title, loc="left", fontsize=12, weight="bold", color="#1a3441")
        ax.set_xlim(0, horizon)
        ax.set_ylim(-.7, 25.5)
        ax.set_yticks([0, 6, 12, 18, 24])
        ax.set_xticks([0, 4000, 8000])
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.tick_params(colors="#43565e", labelsize=9)
        ax.spines[["right", "top"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color("#9da9ae")
        ax.grid(axis="y", lw=.6, color="#dce4e6")
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Seeds with a trained contribution")
    axes[1].set_xlabel("Visits since the interaction began")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(.5,.045),
               frameon=False, ncol=2, fontsize=10.5)
    fig.savefig(HERE / "acquisition.png", dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
