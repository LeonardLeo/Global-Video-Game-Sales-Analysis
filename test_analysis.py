from pathlib import Path

import pandas as pd
import pytest

from data_audit import SOURCE, REGIONS, SALES, load_data, audit
from analysis import group_sales, analyse
from visualise import charts


def test_original_data():
    df=load_data()
    result=audit(df)
    assert result["rows"]==16327
    assert result["distinct_titles"]==11360
    assert result["year_disagreements"]==0
    assert result["duplicate_rows"]==0


def test_reject_tampered_data(tmp_path):
    path=tmp_path/"modified.csv"
    path.write_bytes(SOURCE.read_bytes()+b"\n")
    with pytest.raises(ValueError,match="integrity"):
        load_data(path)


def test_duplicate_rank_rejected(tmp_path):
    df=load_data().head(2)
    df.loc[df.index[1],"Rank"]=df.iloc[0].Rank
    path=tmp_path/"duplicate.csv"
    df.to_csv(path,index=False)
    with pytest.raises(ValueError,match="duplicated"):
        load_data(path,verify=False)


def test_group_totals_and_denominator():
    df=load_data()
    table=group_sales(df,"Genre")
    assert table.records.sum()==len(df)
    assert table.Global_Sales.sum()==pytest.approx(df.Global_Sales.sum())
    assert table.iloc[0].name=="Action"


def test_full_pipeline(tmp_path):
    df=load_data()
    tables,summary=analyse(df,tmp_path)
    charts(tables,tmp_path)
    assert summary["largest_release_cohort"]==2008
    assert summary["leading_genres_by_region"]["JP_Sales"]=="Role-Playing"
    assert sum(summary["regional_shares_percent"].values())==pytest.approx(100,abs=.01)
    for name in ["summary.json","release_cohorts.csv","regional_genre_shares.csv","release_cohorts.png","market_breakdown.png","regional_preferences.png"]:
        assert (tmp_path/name).stat().st_size>0
