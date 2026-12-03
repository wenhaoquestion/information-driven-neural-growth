"""Plot prefix loss differences reconstructed independently from Bernoulli counts."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from verify_results import HERE, PULSE, SCORED, SEEDS, postwarm_losses


def main():
    results = json.loads((HERE / "results.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.55), sharex=True)
    fig.subplots_adjust(left=.085, right=.977, top=.77, bottom=.25, wspace=.20)
    fig.suptitle("Cumulative log loss relative to frozen routing", x=.085, y=.985,
                 ha="left", fontsize=18, fontweight="bold", color="#172c36")
    for ax, condition in zip(axes, ("lasting", "transient")):
        paths = [postwarm_losses(seed, condition)[1] for seed in SEEDS]
        summary = results["conditions"][condition]["summary"]["loss"]["all"]["paired_differences"]
        ax.axhline(0, color="#788990", linewidth=1)
        for arm, label, color, style in (("reversible", "Reversible growth", "#007d7b", "-"),
                                         ("hard", "Hard growth", "#b64b1a", "--")):
            mean = np.mean([p[arm] - p["frozen"] for p in paths], axis=0)
            recorded = summary[f"{arm}_minus_frozen"]["cumulative_nats"]["mean"]
            assert abs(mean[-1] - recorded) < 1e-8
            ax.plot(mean, color=color, linestyle=style, lw=2, label=label)
        ax.set_title(f"{condition.capitalize()} interaction", loc="left", fontsize=13)
        ax.set_xlim(0, SCORED)
        ax.set_xticks((0, 600, 1200, 1800, 2400))
        ax.set_xlabel("Scored visits")
        ax.grid(axis="y", color="#dfe5e7", linewidth=.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color("#93a2a8")
        ax.tick_params(color="#93a2a8")
    axes[0].set_ylabel("Cumulative difference (nats)")
    axes[1].axvline(PULSE, color="#606d71", ls=":", lw=1.2)
    axes[1].annotate("Signal ends", (PULSE, 1), xycoords=("data", "axes fraction"),
                     xytext=(4, -5), textcoords="offset points", va="top", fontsize=9)
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, ncol=2,
               loc="upper left", bbox_to_anchor=(.075, .925))
    fig.text(.085, .055, "Mean of 40 paired seeds. Negative values favor growth. "
             "The vertical scales differ. Both differences stay zero on the control.",
             fontsize=9, color="#465960")
    fig.savefig(HERE / "loss_paths.png", dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
