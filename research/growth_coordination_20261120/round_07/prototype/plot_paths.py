"""Plot paired sequential loss paths directly from the frozen probability ledgers."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np


HERE = Path(__file__).resolve().parent
PANELS = (("lasting", "Lasting change"), ("recurring", "Recurring changes"),
          ("stationary", "Stationary"), ("recurring_phase", "Recurring, phase shifted"))
FIGURE = HERE / "loss_paths.png"


def series(result, condition):
    names = result["phase_policies" if condition == "recurring_phase" else "policies"]
    warm, horizon = result["warm_rows"], result["scored_rows"]
    curves = []
    with np.load(HERE / f"{condition}_ledger.npz", allow_pickle=False) as ledger:
        for seed in result["seeds"]:
            stem = f"seed_{seed}_"
            y = ledger[stem+"labels"][warm:]
            forecasts = ledger[stem+"probabilities"]
            sq, dense = (forecasts[names.index(k)] for k in ("square_share", "dense_share"))
            diff = np.where(y, np.log(dense) - np.log(sq), np.log1p(-dense) - np.log1p(-sq))
            curves.append(np.r_[0., np.cumsum(diff)])
    values = np.stack(curves)
    assert values.shape == (len(result["seeds"]), horizon+1)
    avg = values.mean(axis=0)
    reference = result["conditions"][condition]["summary"]["contrasts"]["square_share_minus_dense_share"]
    assert abs(avg[-1] - reference["mean_nats"]) < 1e-7
    return avg, 1.96 * values.std(axis=0, ddof=1) / np.sqrt(len(values))


def main():
    result = json.loads((HERE / "results.json").read_text())
    horizon = result["scored_rows"]
    x = np.arange(horizon+1)[::16]
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 7))
    fig.subplots_adjust(top=.81, bottom=.16, left=.085, right=.97, wspace=.27, hspace=.49)
    fig.text(.063, .93, "How search timing changed forecast loss", fontsize=22, weight="bold", color="#142d3c")
    fig.text(.065, .873, "Square minus dense cumulative log loss (nats), averaged over 32 paired seeds. "
             "Positive values favor dense search.", fontsize=11, color="#314b55")
    for ax, (case, name) in zip(axes.flat, PANELS, strict=True):
        mean, error = series(result, case)
        for r in range(4):
            start = r*r*1024
            ax.axvspan(start, start+1024, color="#c2d8cd", alpha=.62, lw=0)
        if case == "lasting":
            boundaries = (2701,)
        elif case == "recurring":
            boundaries = (2701, 5438, 8175, 10912, 13649)
        else:
            boundaries = ()
        for b in boundaries:
            ax.axvline(b, color="#626b71", ls=(0, (2, 3)), lw=.85)
        avg, band = mean[::16], error[::16]
        ax.axhline(0, color="#899397", lw=.8)
        ax.fill_between(x, avg-band, avg+band, color="#9ac0dc", alpha=.48, lw=0)
        ax.plot(x, avg, color="#20577b", lw=2)
        ax.scatter([horizon], [avg[-1]], s=22, color="#20577b", zorder=3, clip_on=False)
        ax.set_xlim(0, horizon)
        ax.set_title(f"{name}   {avg[-1]:+,.1f} nats", loc="left", color="#142d3c", weight="bold", fontsize=12)
        ax.set_xticks([0, 4096, 8192, 12288, 16384], labels=["0", "4,096", "8,192", "12,288", "16,384"])
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.tick_params(axis="both", labelsize=9, colors="#485960", length=3)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color("#aab1b4")
    fig.text(.5, .083, "Deployment visit", ha="center", color="#354b55", fontsize=11)
    fig.text(.065, .027, "Green bands mark square sweeps. Dotted lines mark the registered changes. "
             "Blue bands show pointwise paired mean ±1.96 SE. Vertical scales vary.", fontsize=9, color="#43565f")
    fig.savefig(FIGURE, dpi=160, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
