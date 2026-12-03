"""Plot the held-out decision and its paired population effect from recorded data."""
import csv
import os
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as cache:
    os.environ["XDG_CACHE_HOME"] = cache
    os.environ["MPLCONFIGDIR"] = cache
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    with (HERE / "per_seed.csv").open() as f:
        records = list(csv.DictReader(f))
    selected = [r for r in records if r["world"] == "capacity"]
    fig, axs = plt.subplots(1, 2, figsize=(9.8, 3.8), layout="constrained")
    colors = dict(oracle="#816180", capacity="#176d84")
    for world, label in (("capacity", "Two-unit teacher"), ("oracle", "Bayes parent")):
        rows = [r for r in records if r["world"] == world]
        checkpoints = [512, 4096, 32768]
        n_approved = [sum(int(r[f"spectral_approved_{n}"]) for r in rows) for n in checkpoints]
        axs[0].plot(range(3), n_approved, "o-", lw=2.1, label=label, color=colors[world])
        for i, n in enumerate(n_approved):
            axs[0].annotate(str(n), (i, n), xytext=(0, 6), textcoords="offset points",
                            ha="center", fontsize=9, color=colors[world])
    axs[0].set(xticks=range(3), xticklabels=["512", "4,096", "32,768"], yticks=[0,8,16,24,32],
               ylim=(-2.3,33), xlabel="Independent audit labels", ylabel="Cumulative approvals out of 32",
               title="Evidence needed to approve")
    axs[0].legend(frameon=False, loc="upper left")
    selected.sort(key=lambda r: float(r["spectral_gain"]))
    x = np.arange(1, len(selected)+1)
    gains = np.array([float(r["spectral_gain"]) for r in selected])
    accepted = np.array([int(r["spectral_first_approval"]) > 0 for r in selected])
    for flag, color, label, marker in ((True, colors["capacity"], "Approved", "o"),
                                        (False, "#8b5b35", "Not approved", "x")):
        axs[1].scatter(x[accepted == flag], gains[accepted == flag]*1000,
                       color=color, s=29, label=label, marker=marker)
    axs[1].axhline(0, color="#777777", lw=.9)
    axs[1].set(xticks=[1,8,16,24,32], xlabel="Seed ordered by true gain", ylabel="Parent minus split loss (millinats)",
               title="Immediate effect under the two-unit teacher")
    axs[1].legend(frameon=False, loc="upper left")
    for ax in axs:
        ax.spines[["top","right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e1e7e9", lw=.65)
    fig.savefig(HERE/"decisions.png", dpi=160, bbox_inches="tight")
