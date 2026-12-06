# Video Game Sales Analysis

When I look at video game sales, one of the things I find interesting is how differently a game can perform across platforms and geographical markets. A title that does well in North America may not have the same appeal in Japan. A publisher can also have a large total because it has released many games, rather than because every game it publishes sells particularly well.

This project explores those differences using historical game sales data. It brings together an interactive Power BI report and a Python analysis that can be run independently of Power BI. The intention is to understand the distribution of sales, how it varies between platforms and genres, and how much of the recorded market is concentrated among a relatively small number of releases.

![Sales overview showing the leading platforms and regional market shares](docs/sales-overview.svg)

## Where the data comes from

The original analysis was built in Power BI. The table used in that report has been recovered and saved as [a CSV file](data/video_game_sales_powerbi_export.csv), making it possible to reproduce the analysis without needing access to the original external data connection.

The recovered file contains 16,327 records, 11,360 distinct game titles, 31 platforms and 12 genres. Release years range from 1980 to 2020. A record generally represents a game released on a particular platform, rather than an entirely unique game. This matters because some titles are available on several platforms.

The original upstream source and exact sales units have not been independently established from the recovered export. The analysis therefore reports values on the recorded sales scale rather than presenting them as revenue or claiming a confirmed number of physical copies. The source resembles the widely circulated video game sales dataset, but a matching column layout alone does not establish its precise version or licence.

### Understanding the columns

| Field | Meaning in the export |
| --- | --- |
| Rank | Identifier associated with the original sales ranking |
| Name | Title of the game |
| Platform | Platform on which the game was released |
| Year | Recorded release year |
| Genre | Genre assigned to the record |
| Publisher | Publisher name |
| NA_Sales, EU_Sales, JP_Sales, Other_Sales | Sales recorded in the four geographical categories |
| Global_Sales | Recorded worldwide sales |
| Year (groups), Year (Fixed), Year (Updated) | Additional release-year fields retained from the Power BI model |

The first step is to decide what a row represents before grouping the data. For instance, summing the recorded global sales of a game across platforms answers a different question from comparing individual game-platform releases. The Python analysis uses the latter as its basic unit and makes the distinction clear when reporting totals.

## Preparing the data

The recovered CSV remains unchanged. The data loading script checks its SHA-256 hash, which is a fingerprint calculated from the exact bytes of the file. This helps ensure that every run is using the same recovered table.

The script also checks that all required columns are present, sales values are finite and nonnegative, rank identifiers are unique, and the recorded years fall within the supplied range.

The audit found no exact duplicate rows and no duplicated rank identifiers. There is one repeated combination of title, platform and year. It is retained because the source does not provide enough information to establish that the two records represent the same release.

There are also 36 rows with a publisher recorded as N/A and 100 recorded as Unknown. These remain in the dataset, so the overall sales figures are not understated by removing records with incomplete publisher information. They should not be interpreted as the names of real publishing companies.

### Why the regional figures do not always add up

One detail that became apparent during the audit is that the sum of the four regional sales columns does not always match the recorded global figure exactly. In 11,891 records the values agree. In 4,426 records they differ by 0.01, and in ten records they differ by 0.02.

These differences are consistent with independently rounded values. Rather than overwrite the original global sales column, the analysis uses the supplied global values for global comparisons and the sum of the regional values when calculating regional market shares.

## What the analysis shows

### The platforms with the highest recorded sales

| Platform | Recorded global sales |
| --- | ---: |
| PS2 | 1,233.46 |
| X360 | 969.61 |
| PS3 | 949.35 |
| Wii | 909.81 |
| DS | 818.96 |

The PlayStation 2 leads the platform totals in this dataset. That does not automatically make it the most successful platform in every sense. A platform with a large library of releases may accumulate more sales than a platform with fewer games. The summary tables therefore include both the number of records and the mean global sales per record.

Nintendo also leads the publisher totals at 1,784.43, followed by Electronic Arts at 1,093.39 and Activision at 721.41. These values describe the publishers represented in the file. They are not estimates of their total business revenue, which could include hardware, subscriptions and other products.

### How preferences vary across regions

The four regional columns total 8,815.86 on the recorded scale. North America accounts for approximately 49.2% of that amount, Europe for 27.3%, Japan for 14.6% and the Other category for 9.0%.

Action is the leading genre in North America, Europe and the Other category. Japan is different, with Role-Playing games recording the highest regional sales.

The regional genre table divides each genre's sales by the corresponding regional total. This is more useful than simply comparing raw totals when markets are very different in size. A genre can have lower absolute sales in a smaller region while accounting for a larger proportion of that region's recorded market.

### Looking at release years

Games released in 2008 have the largest recorded global sales total, at 678.90. The file contains 1,428 records from that release year. There are slightly more releases recorded in 2009, but their combined sales are lower, at 667.30.

It is worth being careful with the meaning of the year field. The data assigns a release year to each game and provides its recorded sales. It does not provide a transaction date for each sale. The totals grouped by year therefore describe sales associated with games released in each year, not necessarily the volume of sales that occurred during that calendar year.

Coverage becomes particularly sparse after 2016. There are only three records for 2017, none for 2018 or 2019, and one for 2020. A sharp drop in the chart should not be interpreted as evidence that the wider gaming industry experienced a collapse. The later years are displayed separately to draw attention to that limitation.

### How concentrated are the recorded sales?

A useful way to look beyond the biggest titles is to ask how much of the total comes from a small number of records. The highest-selling 164 game-platform records account for 21.2% of the recorded global sales. These records represent approximately one percent of the table.

This helps illustrate why an average can be misleading when the distribution contains a small number of extremely successful releases. A complete comparison should look at the distribution as well as its overall total.

## Opening the original Power BI report

The [original PBIX report](VGSales%20Report.pbix) can be downloaded and opened in Power BI Desktop. It is retained alongside the recovered model table.

The report was designed to allow interactive exploration of the sales data. The Python work provides a separate reproducible route to the source table, aggregate results and charts. It does not change the original report's DAX measures or visuals. The report has not been reopened or retested in Power BI Desktop as part of this work.

## Running the Python analysis

Use Python 3.11, the version tested in GitHub Actions. Clone the repository and open a terminal in the root folder.

```bash
python -m venv .venv
```

Activate the virtual environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` on Windows PowerShell.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python data_audit.py
python visualise.py
```

The final command executes the descriptive analysis and generates all three charts. No additional dataset download is needed.

| Output in results/ | What it contains |
| --- | --- |
| audit.json | Dataset identity checks and data quality summary |
| summary.json | Main findings and interpretation limits |
| genres.csv, platforms.csv, publishers.csv | Sales totals, record counts and means |
| release_cohorts.csv | Sales by release year, with sparse later coverage identified |
| top_releases.csv | The 20 highest-selling game-platform records |
| regional_genre_shares.csv | Genre share within each region |
| release_cohorts.png | Recorded sales by release year |
| market_breakdown.png | Leading genres and platforms |
| regional_preferences.png | Regional genre shares |

## How the code fits together

```text
data/                  Recovered CSV from the Power BI model
data_audit.py          Loads and validates the original export
analysis.py            Groups the data and calculates the summaries
visualise.py           Runs the analysis and generates the charts
test_analysis.py       Regression tests, including full-data execution
docs/                  Verified overview chart and numerical summary
requirements.txt       Python dependencies
VGSales Report.pbix    Original interactive Power BI report
```

The separation between the scripts is intentional. Someone learning data analysis can start with the loading and checking steps before looking at how groups and percentages are calculated. The charts are generated from the same summary tables rather than using separately entered values.

All five automated tests and the complete original-data pipeline passed in [this GitHub Actions run](https://github.com/LeonardLeo/Video-Games-Sales-Analysis/actions/runs/47646530388). The generated tables and charts can be downloaded from its artifact while it is retained.

## Scope of the findings

The dataset is a historical snapshot with uneven coverage, not a complete record of the gaming market. It does not establish prices, development costs, profit margins, current platform popularity or sales dates. Publisher and genre labels are used as supplied rather than consolidated into modern corporate groups. The original external data source and redistribution terms should be confirmed before further redistribution.

Within those boundaries, the project offers a practical way to explore the relationship between release cohorts, platforms, genres, publishers and recorded regional sales.
