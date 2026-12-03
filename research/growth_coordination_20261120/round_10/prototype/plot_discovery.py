"""Plot observed trained use over the full 24-seed denominator, including censored seeds."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).resolve().parent
STYLES = {"compressed":("#007174","-"), "exact":("#343977","-"), "permutation":("#aa6506","--"),
          "lex64":("#a73850","--"), "early":("#686868",":")}


def main():
    d = json.loads((HERE/"results/controlled.json").read_text())
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), sharex=True, sharey=True)
    horizon = d["visits"]-d["onset"]
    for ax, (law,title) in zip(axes, (("parity18","Strong single edge"),("parity075","Weak single edge"),
                                      ("two_edges","Both disjoint edges")), strict=True):
        rows = d["conditions"][law]["seeds"]
        for arm,(color,line) in STYLES.items():
            clocks = [r["search"][arm]["acquisition"]["order"]["first_nonzero_post"]["all_visit"] for r in rows]
            times = sorted(t-d["onset"] for t in clocks if t is not None)
            ax.step([0,*times,horizon], [0,*[n/len(rows) for n in range(1,len(times)+1)],len(times)/len(rows)],
                    where="post",color=color,ls=line,lw=1.8,label=arm)
        ax.set_title(title,loc="left",fontweight="bold",fontsize=12)
        ax.grid(axis="y",lw=.65,color="#dadde0")
        ax.set_axisbelow(True)
        ax.spines[["top","right"]].set_visible(False)
        ax.set_xlim(0,horizon)
        ax.set_xticks([0,2500,5000,7500,10000],["0","2.5k","5k","7.5k","10k"])
        ax.set_ylim(-.025,1.025)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:.0%}"))
    axes[0].set_ylabel("Share of all 24 seeds")
    fig.supxlabel("Scored visits since signal onset",y=.13,fontsize=10)
    handles,labels = axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,ncol=5,loc="lower center",bbox_to_anchor=(.5,-.002),frameon=False,fontsize=10)
    fig.subplots_adjust(left=.08,right=.992,top=.88,bottom=.27,wspace=.19)
    fig.savefig(HERE/"results/discovery.png",dpi=170,bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
