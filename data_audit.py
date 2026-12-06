"""Validate the exact Power BI sales export without changing source records."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

SOURCE = Path("data/video_game_sales_powerbi_export.csv")
SOURCE_SHA256 = "1257717f83279ab63df312d71834d783941299cd4e3fb77d7a7fa647dc1dac61"
REGIONS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
SALES = REGIONS + ["Global_Sales"]
FIELDS = ["Rank", "Name", "Platform", "Year", "Genre", "Publisher", *SALES,
          "Year (groups)", "Year (Fixed)", "Year (Updated)"]


def load_data(path=SOURCE, verify=True):
    path = Path(path)
    if verify and hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Original CSV integrity check failed")
    df = pd.read_csv(path, keep_default_na=False)
    if list(df.columns) != FIELDS:
        raise ValueError("Unexpected source columns")
    if df.empty or df.Rank.duplicated().any():
        raise ValueError("Empty table or duplicated rank identifiers")
    for field in ["Rank", "Year", "Year (Updated)", *SALES]:
        df[field] = pd.to_numeric(df[field], errors="raise")
    if not df[SALES].ge(0).all().all() or not df[SALES].lt(float("inf")).all().all():
        raise ValueError("Sales must be finite and nonnegative")
    if not df.Year.between(1980, 2020).all():
        raise ValueError("Unexpected release year")
    if any(df[field].str.strip().eq("").any() for field in ["Name", "Platform", "Genre"]):
        raise ValueError("Missing game, platform or genre")
    if verify and len(df) != 16327:
        raise ValueError("Unexpected number of original records")
    return df


def audit(df):
    differences = (df[REGIONS].sum(axis=1) - df.Global_Sales).abs().round(2)
    return {
        "rows": len(df), "columns": len(df.columns),
        "distinct_titles": int(df.Name.nunique()),
        "platforms": int(df.Platform.nunique()), "genres": int(df.Genre.nunique()),
        "year_min": int(df.Year.min()), "year_max": int(df.Year.max()),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_title_platform_year": int(df.duplicated(["Name","Platform","Year"]).sum()),
        "publisher_na": int(df.Publisher.eq("N/A").sum()),
        "publisher_unknown": int(df.Publisher.eq("Unknown").sum()),
        "year_disagreements": int(df.Year.ne(df["Year (Updated)"]).sum()),
        "regional_rounding_difference_counts": {
            str(k): int(v) for k, v in differences.value_counts().sort_index().items()
        },
        "recorded_sales_totals": {k: round(float(v), 2) for k, v in df[SALES].sum().items()},
        "release_year_counts": {str(k): int(v) for k,v in df.Year.value_counts().sort_index().items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=Path("results/audit.json"))
    args = parser.parse_args()
    result = audit(load_data(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
