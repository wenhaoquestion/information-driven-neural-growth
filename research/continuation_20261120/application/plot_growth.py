"""Plot the recorded chronological scores and growth decisions."""
import calendar
from datetime import datetime
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
metrics = json.loads((HERE/"metrics.json").read_text())
with TemporaryDirectory() as cache:
    os.environ["XDG_CACHE_HOME"] = cache
    os.environ["MPLCONFIGDIR"] = cache
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as dates

    fig, (ax, loss) = plt.subplots(2,1,figsize=(9.0,5.7),layout="constrained")
    events = [datetime.fromisoformat(e["date"]) for e in metrics["split_events"]]
    x = [datetime(2011,1,1), *events, datetime(2012,12,31)]
    ax.step(x,[1,*range(2,2+len(events)),1+len(events)],where="post",lw=2,color="#176982")
    ax.axvline(datetime(2012,1,1),color="#777777",ls="--",lw=1)
    ax.annotate("2012 evaluation begins", (datetime(2012,1,1),4), xytext=(5,0),
                textcoords="offset points",fontsize=9)
    ax.set(title="Growth of the online demand model",ylabel="Deployed leaves",yticks=[1,5,10,15,20,25])
    ax.xaxis.set_major_locator(dates.MonthLocator(bymonth=[1,4,7,10]))
    ax.xaxis.set_major_formatter(dates.DateFormatter("%b %Y"))
    for key, label, color in (("growing","Growing tree","#176982"),("frozen_routing","Frozen tree","#8d623e"),
                              ("logistic","Online logistic","#5a477e")):
        y = [metrics["groups"][f"2012-{m:02}"]["arms"][key]["log_loss"] for m in range(1,13)]
        loss.plot(range(1,13),y,lw=2,marker="o",ms=3.5,label=label,color=color)
    loss.set(title="2012 forecasts scored before each outcome was observed",ylabel="Log loss (nats/hour)",
             xticks=list(range(1,13)),xticklabels=[calendar.month_abbr[i] for i in range(1,13)])
    loss.legend(ncol=3,frameon=False,loc="upper right")
    for panel in (ax,loss):
        panel.grid(axis="y",color="#e2e6e9",lw=.7)
        panel.spines[["top","right"]].set_visible(False)
    fig.savefig(HERE/"growth_and_loss.png",dpi=155)
