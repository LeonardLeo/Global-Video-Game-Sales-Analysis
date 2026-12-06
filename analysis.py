"""Summarise reported game sales by release cohort, region, genre and platform."""
import argparse
import json
from pathlib import Path

import pandas as pd

from data_audit import SOURCE, REGIONS, SALES, load_data, audit


def group_sales(df, field):
    result = df.groupby(field, dropna=False)[SALES].sum().round(2)
    result["records"] = df.groupby(field, dropna=False).size()
    result["mean_global_sales"] = (result.Global_Sales / result.records).round(4)
    return result.sort_values("Global_Sales", ascending=False)


def analyse(df, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    tables = {name: group_sales(df, field) for name, field in
              [("genres","Genre"), ("platforms","Platform"),
               ("publishers","Publisher"), ("release_cohorts","Year")]}
    tables["release_cohorts"] = tables["release_cohorts"].sort_index()
    tables["release_cohorts"]["sparse_after_2016"] = tables["release_cohorts"].index > 2016
    for name, table in tables.items():
        table.to_csv(output / f"{name}.csv")
    top = df.sort_values(["Global_Sales","Rank"], ascending=[False,True]).head(20)
    top[["Rank","Name","Platform","Year",*SALES]].to_csv(output/"top_releases.csv",index=False)
    # Use regional totals as the denominator, not the independently rounded global total.
    region_totals = df[REGIONS].sum()
    region_share = (region_totals / region_totals.sum() * 100).round(3)
    region_genres = tables["genres"][REGIONS].div(region_totals,axis=1)*100
    region_genres.round(3).to_csv(output/"regional_genre_shares.csv")
    n_top = max(1, (len(df)+99)//100)
    total = float(df.Global_Sales.sum())
    summary = {
        "audit": audit(df),
        "leading_genres_by_region": region_genres.idxmax().to_dict(),
        "regional_shares_percent": region_share.to_dict(),
        "top_one_percent_records": n_top,
        "top_one_percent_sales_share": round(float(df.nlargest(n_top,"Global_Sales").Global_Sales.sum()/total),6) if total else None,
        "leading_genres": tables["genres"].Global_Sales.head(5).to_dict(),
        "leading_platforms": tables["platforms"].Global_Sales.head(5).to_dict(),
        "leading_publishers": tables["publishers"].Global_Sales.head(5).to_dict(),
        "largest_release_cohort": int(tables["release_cohorts"].Global_Sales.idxmax()),
        "interpretation": "Sales attached to release cohorts, not transactions during a calendar year. Sparse coverage after 2016. Source units and provenance require confirmation."
    }
    (output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))
    return tables, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE)
    parser.add_argument("--output",type=Path,default=Path("results"))
    args = parser.parse_args()
    analyse(load_data(args.input),args.output)


if __name__ == "__main__":
    main()
