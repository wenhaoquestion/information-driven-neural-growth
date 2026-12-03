"""Reconstruct parity acquisition and cumulative loss from the frozen synthetic ledger."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np


HERE = Path(__file__).resolve().parent


def main():
    result = json.loads((HERE / "results.json").read_text())
    group = result["conditions"]["parity"]
    n, onset = result["scored_visits"], result["onset"]
    seeds = group["seeds"]
    admissions = np.array([row["discovery"]["admitted_visit"] for row in seeds], dtype=int)
    x = np.arange(n+1)
    fig, (ax, loss_ax) = plt.subplots(2, 1, sharex=True, figsize=(9.4, 6.9),
                                      gridspec_kw={"height_ratios": [1, 1.6]})
    fig.subplots_adjust(left=.13, right=.96, top=.80, bottom=.16, hspace=.35)
    fig.text(.08, .935, "Discovering and training the hidden pair", fontsize=21, weight="bold", color="#172f39")
    fig.text(.08, .878, "24 paired synthetic runs  ·  12 main effects and 66 possible pair products",
             fontsize=11, color="#3b535d")
    ax.step(x, (x[:, None] >= admissions).sum(axis=1), where="post", lw=2.4, color="#137866")
    ax.axhline(len(seeds), color="#759186", lw=.7, ls=":")
    ax.set_ylim(-.8, 26)
    ax.set_yticks([0, 8, 16, 24])
    ax.set_ylabel("Seeds with pair\nadmitted")
    ax.text(onset+65, 24, "Interaction begins", fontsize=9, va="top", color="#604b44")
    modes = {"growing": ("Growing", "#137866"), "fixed4": ("Warm fixed four", "#a66a1d"),
             "full": ("Fixed all 66", "#415b95")}
    subset = np.r_[0, np.arange(16, n+1, 16)]
    curves = {m: [] for m in modes}
    with np.load(HERE / "parity_ledger.npz", allow_pickle=False) as archive:
        for row in seeds:
            prefix = f"seed_{row['seed']}_"
            y = archive[prefix+"labels"][result["warm_rows"]:]
            p = archive[prefix+"probabilities"]
            losses = np.where(y, -np.log(p), -np.log1p(-p))
            baseline = losses[result["policies"].index("linear")]
            for m in modes:
                gap = losses[result["policies"].index(m)] - baseline
                curves[m].append(np.r_[0., np.cumsum(gap)][subset])
    for mode, (label, color) in modes.items():
        mean = np.mean(curves[mode], axis=0)
        target = group["summary"]["policies"][mode]["loss_nats"] - group["summary"]["policies"]["linear"]["loss_nats"]
        assert abs(mean[-1] - target) < 1e-7
        loss_ax.plot(subset, mean, label=label, color=color, lw=2.3)
    loss_ax.axhline(0, color="#879093", lw=.8)
    loss_ax.set_ylabel("Mean cumulative loss\nminus linear (nats)")
    loss_ax.legend(loc="lower left", frameon=False, fontsize=9.5)
    for a in (ax, loss_ax):
        a.axvline(onset, color="#8f6f62", ls="--", lw=1)
        a.set_xlim(0, n)
        a.spines[["top", "right"]].set_visible(False)
        a.spines[["bottom", "left"]].set_color("#a1adb2")
        a.tick_params(colors="#43565e", labelsize=9)
        a.grid(axis="y", color="#e2e8e8", lw=.6)
        a.set_axisbelow(True)
    loss_ax.set_xticks([0, 2048, 4096, 6144, 8192, 10240, 12288])
    loss_ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    loss_ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    loss_ax.set_xlabel("Deployment visit")
    fig.text(.08, .046, "Lower loss is better. Admissions occur after the closing label of a 64-visit cold test.",
             color="#43565e", fontsize=10)
    fig.savefig(HERE / "parity_discovery.png", dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
