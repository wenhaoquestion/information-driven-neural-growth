"""Average served coefficients over all registered seeds, independently of whether a birth occurred."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
STYLES={"selected":("#08766a","-"),"blind":("#ad5b0e","--"),"explicit":("#34367e","-."),"rank2":("#8c446d",":")}


def main():
    doc=json.loads((OUT/"controlled.json").read_text())
    modes=doc["policies"]; ns=range(91100,91124); x=np.arange(1,12289)
    f,axes=plt.subplots(2,2,figsize=(10,5.3),sharex=True,sharey="row")
    for j,(law,name,cd) in enumerate((("strong_disjoint","Strong disjoint change", -1.2),
                                      ("weak_disjoint","Weak disjoint change",-.6))):
        with np.load(OUT/(law+".npz"),allow_pickle=False) as data:
            avg=sum(data[f"seed_{s}_effective_pairs"] for s in ns)/len(ns)
        for edge in range(2):
            ax=axes[edge,j]
            truth=np.full(len(x),1.2) if edge==0 else np.where(x<2049,0,cd)
            ax.step(x,truth,where="post",color="#181818",lw=1.1,ls="--",label="generating coefficient")
            for m,(color,line) in STYLES.items():
                ax.plot(x,avg[modes.index(m),edge],color=color,ls=line,lw=1.2,label=m)
            ax.axvline(2049,color="#88909a",alpha=.7,lw=.9)
            ax.grid(axis="y",color="#e0e4e8",lw=.7)
            ax.spines[["right","top"]].set_visible(False)
            ax.set_xlim(0,12288)
            if j==0: ax.set_ylabel(("AB" if edge==0 else "CD")+" coefficient")
            if edge==0: ax.set_title(name,fontsize=12,loc="left",weight="bold")
            else: ax.set_xlabel("Scored visit")
            ax.set_xticks([1,2049,6000,12000],["1","2,049","6,000","12,000"])
    handles,labels=axes[0,0].get_legend_handles_labels()
    f.legend(handles,labels,loc="lower center",ncol=5,frameon=False,fontsize=9)
    f.subplots_adjust(left=.09,right=.99,top=.91,bottom=.17,hspace=.23,wspace=.12)
    f.savefig(OUT/"effective_coefficients.png",dpi=160,bbox_inches="tight")
    plt.close(f)


if __name__=="__main__":
    main()
