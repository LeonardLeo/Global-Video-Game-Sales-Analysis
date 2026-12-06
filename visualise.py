"""Create readable visual summaries directly from the verified sales tables."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from data_audit import SOURCE, REGIONS, load_data
from analysis import analyse


def charts(tables, output):
    output = Path(output)
    with plt.rc_context({"font.size":10, "axes.spines.top":False, "axes.spines.right":False,
                         "figure.facecolor":"#f6f4ef","axes.facecolor":"#f6f4ef"}):
        years = tables["release_cohorts"]
        fig, ax = plt.subplots(figsize=(11,5))
        normal = years.loc[years.index<=2016]
        sparse = years.loc[years.index>2016]
        ax.bar(normal.index,normal.Global_Sales,color="#456d76",width=.8)
        ax.bar(sparse.index,sparse.Global_Sales,color="#ce9e70",width=.8,label="Sparse source coverage")
        ax.set(title="Recorded sales by game release year",xlabel="Release year",ylabel="Recorded global sales")
        ax.legend(frameon=False)
        fig.text(.1,.015,"Release cohorts, not sales transactions by calendar year. Missing years are not assumed to have zero sales.",fontsize=9)
        fig.tight_layout(rect=[0,.05,1,1])
        fig.savefig(output/"release_cohorts.png",dpi=160)
        plt.close(fig)

        fig, axes = plt.subplots(1,2,figsize=(12,6))
        for ax, name, title in zip(axes,["genres","platforms"],["Genres","Platforms"]):
            top=tables[name].Global_Sales.head(10).sort_values()
            ax.barh(top.index,top.values,color="#456d76")
            ax.set(title=title,xlabel="Recorded global sales")
            for i,v in enumerate(top.values):
                ax.text(v,i,f" {v:,.1f}",va="center",fontsize=8)
            ax.set_xlim(0,top.max()*1.18)
        fig.suptitle("Where recorded sales are concentrated",fontsize=17,fontweight="bold")
        fig.tight_layout()
        fig.savefig(output/"market_breakdown.png",dpi=160)
        plt.close(fig)

        shares = tables["genres"][REGIONS]
        shares = shares.div(shares.sum(axis=0),axis=1)*100
        fig,ax=plt.subplots(figsize=(10,6))
        image=ax.imshow(shares.values,cmap="YlGnBu",vmin=0,vmax=shares.values.max())
        ax.set_xticks(range(4),["North America","Europe","Japan","Other"])
        ax.set_yticks(range(len(shares)),shares.index)
        for i,row in enumerate(shares.values):
            for j,value in enumerate(row):
                ax.text(j,i,f"{value:.1f}%",ha="center",va="center",color="white" if value>shares.values.max()*.60 else "#182d36",fontsize=9)
        ax.set_title("Genre share within each recorded regional market")
        fig.colorbar(image,ax=ax,label="Share of regional sales (%)")
        fig.tight_layout()
        fig.savefig(output/"regional_preferences.png",dpi=160)
        plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE)
    parser.add_argument("--output",type=Path,default=Path("results"))
    args=parser.parse_args()
    tables,_=analyse(load_data(args.input),args.output)
    charts(tables,args.output)
