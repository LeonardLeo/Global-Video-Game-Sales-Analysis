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



def portfolio_overview(tables, output):
    """Compare platform market composition without equating sales units to revenue."""
    import numpy as np
    from matplotlib.ticker import FuncFormatter
    top = tables["platforms"].head(8)
    region_totals = tables["platforms"][REGIONS].sum()
    regional = region_totals / region_totals.sum()
    colours = ["#3b4d7b", "#b27343", "#9072a1", "#a4a9b4"]
    labels = ["North America", "Europe", "Japan", "Other"]
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":10,
                         "figure.facecolor":"white","axes.facecolor":"white",
                         "axes.spines.top":False,"axes.spines.right":False,
                         "text.color":"#262734","axes.labelcolor":"#262734"}):
        fig=plt.figure(figsize=(12,7.2))
        grid=fig.add_gridspec(2,1,height_ratios=[1,3.4],left=.14,right=.91,top=.77,bottom=.12,hspace=.65)
        fig.text(.08,.94,"VIDEO GAME SALES  /  1980–2020",fontsize=11,fontweight="bold",color="#575a6b")
        fig.text(.08,.865,"Where the major platforms sold",fontsize=29,fontweight="bold")
        fig.text(.08,.815,"Eight leading platforms by reported global sales; regional totals shown separately.",fontsize=11,color="#575a6b")
        ax=fig.add_subplot(grid[0])
        cumulative=0
        for share, colour, label in zip(regional,colours,labels):
            ax.barh([0],[share],left=cumulative,color=colour,height=.36)
            ax.text(cumulative+share/2,0,f"{share:.1%}",ha="center",va="center",color="white" if label!="Other" else "#262734",fontweight="bold")
            ax.text(cumulative+share/2,-.36,label,ha="center",va="top",fontsize=9)
            cumulative+=share
        ax.set_xlim(0,1);ax.set_ylim(-.63,.4);ax.axis("off")
        ax.set_title("Regional share across all platform records",loc="left",fontsize=12,pad=8,fontweight="bold")
        ax=fig.add_subplot(grid[1])
        y=np.arange(len(top));left=np.zeros(len(top))
        for field,colour in zip(REGIONS,colours):
            values=top[field].to_numpy()
            ax.barh(y,values,left=left,height=.60,color=colour)
            left+=values
        for i,(platform,row) in enumerate(top.iterrows()):
            ax.text(left[i]+max(left)*.018,i,f"{row.Global_Sales:,.1f}",va="center",fontsize=10,fontweight="bold")
        ax.set_yticks(y,top.index);ax.invert_yaxis();ax.set_xlim(0,max(left)*1.17)
        ax.set_xlabel("Recorded regional sales (source units)")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:f"{x:,.0f}"))
        ax.grid(axis="x",color="#e6e7eb");ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False);ax.spines["bottom"].set_color("#d2d4dc")
        ax.tick_params(axis="y",length=0)
        ax.set_title("Regional sales mix by platform",loc="left",fontsize=12,fontweight="bold",pad=14)
        fig.text(.08,.042,"Labels at bar ends are the separately recorded global totals; small discrepancies may arise from rounding.",fontsize=9,color="#575a6b")
        fig.savefig(Path(output)/"portfolio_overview.png",dpi=160)
        plt.close(fig)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE)
    parser.add_argument("--output",type=Path,default=Path("results"))
    args=parser.parse_args()
    tables,_=analyse(load_data(args.input),args.output)
    charts(tables,args.output)
    portfolio_overview(tables,args.output)
