"""Plot observed month-end cumulative paired loss from the I-94 replay."""
import calendar
from bisect import bisect_left
from datetime import datetime
import itertools
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent


def main():
    result = json.loads((HERE / "results.json").read_text())
    months = sorted(result["monthly"])
    dates = [datetime.fromisoformat(result["evaluation"]["first"])]
    for month in months:
        year, number = map(int, month.split("-"))
        dates.append(datetime(year, number, calendar.monthrange(year, number)[1]))
    cumulative = [0, *itertools.accumulate(result["monthly"][m]["paired_nats"] for m in months)]
    split_time = next(datetime.fromisoformat(event["timestamp"]) for event in result["events"]
                      if event["phase"] == "evaluation")
    # Both arms served the same forecast through the first split's triggering label.
    index = bisect_left(dates, split_time)
    dates.insert(index, split_time)
    cumulative.insert(index, 0.)
    fig, ax = plt.subplots(figsize=(8.2, 3.4), layout="constrained")
    ax.set_title("Cost of continued growth on westbound I-94", loc="left", fontweight="bold")
    ax.set_ylabel("Growing minus frozen\ncumulative log loss (nats)")
    ax.axhline(0, color="#696d75", lw=0.9)
    ax.axvline(split_time, color="#7b644c", ls="--", lw=1)
    ax.text(split_time, 0.95, f"  Split, {split_time:%b} {split_time.day}", va="top",
            transform=ax.get_xaxis_transform(), color="#614d3d")
    ax.plot(dates, cumulative, lw=2, ms=3.6, marker="o", color="#205579")
    ax.annotate(f"{cumulative[-1]:+.2f}", (dates[-1], cumulative[-1]), xytext=(5, 3),
                textcoords="offset points", color="#205579", fontweight="bold")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.tick_params(length=0, pad=6)
    ax.grid(axis="y", alpha=0.22)
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(x=0.07, y=0.12)
    fig.savefig(HERE / "monthly_loss.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()
