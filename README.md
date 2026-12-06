# Video Game Sales Analysis

This project examines video game sales by platform, genre, publisher and region. I used Python for the data analysis and Power BI to present the results in an interactive report.

The analysis covers 16,327 records with release years ranging from 1980 to 2020. I wanted to compare the performance of different gaming platforms, identify the genres that sold well in each region and see how much of the total sales came from the best-selling games.

![Sales by platform and region](docs/sales-overview.svg)

## Dataset

The [dataset](data/video_game_sales_powerbi_export.csv) contains 11,360 distinct game titles across 31 platforms and 12 genres. A game released on several platforms can appear more than once. For example, sales of a title on the PlayStation 2 and sales of the same title on the Xbox are recorded separately. Each row is therefore treated as a game release on a particular platform when calculating sales per record.

| Column | Description |
| --- | --- |
| Rank | Position in the source sales ranking |
| Name | Game title |
| Platform | Gaming platform |
| Year | Release year |
| Genre | Game genre |
| Publisher | Publisher |
| NA_Sales | North American sales |
| EU_Sales | European sales |
| JP_Sales | Japanese sales |
| Other_Sales | Sales in other regions |
| Global_Sales | Worldwide sales |
| Year (groups), Year (Fixed), Year (Updated) | Additional year fields used in the Power BI model |

The CSV does not include a definition of the sales units or identify the upstream data provider. All figures in this analysis are reported on the scale used in the dataset. They should not be read as monetary revenue.

## Data preparation

Before aggregating sales, the Python script checks for missing fields, duplicate rank identifiers, invalid release years and negative or non-finite sales values. A SHA-256 check ensures that the same source file is used whenever the analysis is run.

| Data quality check | Result |
| --- | ---: |
| Exact duplicate rows | 0 |
| Duplicate rank identifiers | 0 |
| Repeated title, platform and year combinations | 1 |
| Publishers recorded as N/A | 36 |
| Publishers recorded as Unknown | 100 |
| Differences between Year and Year (Updated) | 0 |

I kept the records with missing publisher information because they still contain valid sales data. Removing them would reduce the overall sales totals. The repeated title, platform and year combination is also retained, as those three fields alone are not enough to establish that two records represent the same release.

### Regional and global sales

The sum of North American, European, Japanese and Other sales differs slightly from the global sales figure in some records.

| Absolute difference | Number of records |
| ---: | ---: |
| 0.00 | 11,891 |
| 0.01 | 4,426 |
| 0.02 | 10 |

Independent rounding could explain these differences. Global comparisons use the Global_Sales column as provided. Regional percentages are calculated using the sum of the four regional columns so that the percentages add up to approximately 100%.

## Analysis and findings

### Platform performance

The PlayStation 2 recorded the highest combined sales of any platform in the dataset. It was followed by the Xbox 360 and PlayStation 3.

| Platform | Global sales |
| --- | ---: |
| PlayStation 2 | 1,233.46 |
| Xbox 360 | 969.61 |
| PlayStation 3 | 949.35 |
| Wii | 909.81 |
| Nintendo DS | 818.96 |

Total sales alone are not enough to compare platforms with libraries of different sizes. The analysis also calculates the number of releases and mean sales per release for each platform. This allows platforms with fewer games to be compared with those that have a much larger catalogue.

### Publisher performance

| Publisher | Global sales |
| --- | ---: |
| Nintendo | 1,784.43 |
| Electronic Arts | 1,093.39 |
| Activision | 721.41 |
| Sony Computer Entertainment | 607.28 |
| Ubisoft | 473.54 |

Nintendo leads the publisher totals and accounts for about a fifth of global sales in the dataset. Publisher names are grouped as recorded, rather than combined according to current company ownership. These figures cover game sales in the dataset, not the publishers' wider business activities.

### Genre performance

| Genre | Global sales |
| --- | ---: |
| Action | 1,722.88 |
| Sports | 1,309.24 |
| Shooter | 1,026.20 |
| Role-Playing | 923.84 |
| Platform | 829.15 |

Action games lead global sales, but the regional comparison shows that the same genre does not lead in every market.

### Regional sales

| Region | Recorded sales | Share of regional total | Leading genre |
| --- | ---: | ---: | --- |
| North America | 4,333.43 | 49.2% | Action |
| Europe | 2,409.12 | 27.3% | Action |
| Japan | 1,284.30 | 14.6% | Role-Playing |
| Other | 789.01 | 9.0% | Action |

North America accounts for almost half of the recorded regional sales. Japan has a smaller share of the overall total, but its best-selling genre is Role-Playing rather than Action.

To compare genres between markets of different sizes, the analysis calculates the percentage of each region's sales attributable to each genre. For example, Japanese sales of Role-Playing games are divided by total Japanese sales. This allows the relative performance of a genre to be compared between regions without the results being dominated by the size of the North American market.

### Sales by release year

Games released in 2008 account for the highest combined global sales. The dataset contains 1,428 records for that year and 1,431 for 2009, although the combined sales of the 2009 releases are lower.

The year column describes when a game was released, not when individual purchases took place. The chart groups the recorded sales of games by their release year. It is therefore not a year-by-year record of transactions in the gaming industry.

Although the dataset extends to 2020, it contains very few releases after 2016. Only three records are from 2017 and one is from 2020. There are no records for 2018 or 2019. The chart distinguishes these later years to avoid presenting gaps in the data as a decline in industry sales.

### Sales concentration

The combined global sales figure for the dataset is 8,820.36. The 164 best-selling releases account for 21.2% of this total, despite representing only about 1% of all records.

This is one reason the project includes both total sales and average sales per release. A publisher or platform can have a high total because of a few particularly successful games, a large number of releases, or a combination of both.

## Power BI report

Download the [Power BI report](VGSales%20Report.pbix) and open it using Power BI Desktop. The report provides an interactive view of the sales data, with comparisons by platform, publisher, genre and region.

The Python analysis can also be used independently of Power BI. It generates the numerical summaries and charts directly from the CSV.

## Running the Python analysis

Python 3.11 is the tested version. Clone the repository and open a terminal in the project directory.

```bash
python -m venv .venv
```

Activate the virtual environment using `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` on Windows PowerShell.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python data_audit.py
python visualise.py
```

The audit command checks the dataset. The visualisation command runs the analysis, saves the summary tables and produces the charts. All files are written to the `results/` directory.

| Output | Contents |
| --- | --- |
| audit.json | Dataset checks and record counts |
| summary.json | Main results |
| genres.csv | Sales totals and means by genre |
| platforms.csv | Sales totals and means by platform |
| publishers.csv | Sales totals and means by publisher |
| release_cohorts.csv | Sales grouped by release year |
| top_releases.csv | The 20 highest-selling game-platform records |
| regional_genre_shares.csv | Genre percentages for each region |
| release_cohorts.png | Sales by release year |
| market_breakdown.png | Leading genres and platforms |
| regional_preferences.png | Comparison of regional genre shares |

## Repository structure

```text
data/                  Video game sales dataset
data_audit.py          Data loading and validation
analysis.py            Sales aggregations and regional comparisons
visualise.py           Chart generation
test_analysis.py       Automated tests
docs/                  Sales overview and numerical summary
requirements.txt       Python dependencies
VGSales Report.pbix    Interactive Power BI report
```

The Python workflow has five automated tests covering source integrity, duplicate rank validation, group totals and execution of the complete analysis. All five passed on the full dataset. The [GitHub Actions results](https://github.com/LeonardLeo/Video-Games-Sales-Analysis/actions/runs/47646992335) and [numerical summary](docs/verified-summary.json) are available for reference. The tests do not cover the Power BI report itself.

## Data limitations

The analysis is limited to the releases and sales figures present in the dataset. It does not contain transaction dates, selling prices, development costs or profit margins. It cannot be used to estimate current market share or changes in revenue. The exact upstream source, sales units and redistribution terms have not been confirmed.
