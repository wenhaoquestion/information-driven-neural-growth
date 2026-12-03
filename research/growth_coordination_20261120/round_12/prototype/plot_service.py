"""Plot actual service of the changed entry, averaging all 24 seeded paths."""
from itertools import combinations
from pathlib import Path
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

OUT=Path(__file__).resolve().parent/"results"


def main():
    figure,axes=plt.subplots(1,3,figsize=(12,3.7),sharex=True,sharey=True)
    pairs=list(combinations(range(12),2))
    for ax,(law,title) in zip(axes,(("replace_cd","Replace AB with −CD"),("reverse_ab","Reverse AB to −AB"),
                                    ("remove_ab","Remove AB")),strict=True):
        curves=[]
        with np.load(OUT/(law+".npz"),allow_pickle=False) as data:
            for seed in range(91200,91224):
                roles=list(range(12)); random.Random(seed+1000000).shuffle(roles)
                a,b,c,d=roles[1:5]
                target=0 if law=="remove_ab" else 1+4*pairs.index(tuple(sorted((c,d) if law=="replace_cd" else (a,b))))
                curves.append(data[f"seed_{seed}_incumbent_ids"][:,:,56:]==target)
        mean=np.mean(curves,axis=0)
        steps=np.arange(160)
        for k,d in enumerate((2,1)):
            for m,name,color in ((4,"Permanent","#98452f"),(5,"Replaceable","#066c76")):
                ax.step(steps,mean[k,m],where="post",label=f"{name}, delay {d}",color=color,
                        ls="-" if d==2 else "--",lw=2.1 if d==2 else 1.4)
        ax.set_title(title,loc="left",weight="bold",fontsize=12)
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",color="#e0e5e6",lw=.7)
        ax.set_xlim(0,159); ax.set_ylim(-.02,1.025)
        ax.set_xticks([0,40,80,120,159]); ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    axes[0].set_ylabel("Share of seeds serving changed law")
    figure.supxlabel("Scored blocks since the change",fontsize=10,y=.125)
    h,l=axes[0].get_legend_handles_labels()
    figure.legend(h,l,ncol=4,loc="lower center",frameon=False,fontsize=9)
    figure.subplots_adjust(left=.078,right=.995,bottom=.25,top=.87,wspace=.16)
    figure.savefig(OUT/"changed_service.png",dpi=165,bbox_inches="tight"); plt.close(figure)


if __name__=="__main__":
    main()
