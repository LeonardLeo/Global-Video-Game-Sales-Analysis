# Video Game Sales Analysis

For this project, I worked with sales data for video games released between 1980 and 2020. I looked at the best-selling games, publishers, genres and gaming platforms, and compared sales across different regions. Action games, for example, had the highest sales in North America and Europe, while role-playing games sold the most in Japan.

The dataset contains 16,327 records. I used Power BI for the interactive report and Python to check the data, calculate sales totals and create charts.

![Sales by platform and region](docs/sales-overview.svg)

## Dataset

The [dataset](data/video_game_sales_powerbi_export.csv) contains 11,360 distinct game titles across 31 platforms and 12 genres. Games released on more than one platform appear separately. For example, a game's PlayStation 2 sales and Xbox sales have their own records. I used each of these records as a separate release when calculating average sales.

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

Sales figures are shown as recorded in the CSV. The original data provider and unit of measurement are not specified, so the figures are not treated as revenue.

## Data preparation

Before calculating the sales totals, I checked for missing values, duplicate ranks, invalid release years and negative or non-finite sales figures. The script also checks the file's SHA-256 hash to verify that the source data has not changed.

| Data quality check | Result |
| --- | ---: |
| Exact duplicate rows | 0 |
| Duplicate rank identifiers | 0 |
| Repeated title, platform and year combinations | 1 |
| Publishers recorded as N/A | 36 |
| Publishers recorded as Unknown | 100 |
| Differences between Year and Year (Updated) | 0 |

I kept the records without a known publisher because their sales figures are still useful. I also kept the repeated title, platform and year combination since there was not enough information to establish whether it was a duplicate.

### Regional and global sales

The sum of North American, European, Japanese and Other sales differs slightly from the global sales figure in some records.

| Absolute difference | Number of records |
| ---: | ---: |
| 0.00 | 11,891 |
| 0.01 | 4,426 |
| 0.02 | 10 |

The differences may be due to rounding. I used `Global_Sales` for worldwide totals and the sum of the four regional columns when calculating regional market shares.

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

Some platforms had far more games than others. To account for that, I calculated the number of releases and average sales per release alongside the total for each platform.

### Publisher performance

| Publisher | Global sales |
| --- | ---: |
| Nintendo | 1,784.43 |
| Electronic Arts | 1,093.39 |
| Activision | 721.41 |
| Sony Computer Entertainment | 607.28 |
| Ubisoft | 473.54 |

Nintendo accounts for about a fifth of all global sales in the dataset. I grouped publishers by the names recorded in the data, without combining companies that now share the same owner.

### Genre performance

| Genre | Global sales |
| --- | ---: |
| Action | 1,722.88 |
| Sports | 1,309.24 |
| Shooter | 1,026.20 |
| Role-Playing | 923.84 |
| Platform | 829.15 |

Action games had the highest global sales, followed by Sports and Shooter games. The picture was different in Japan.

### Regional sales

| Region | Recorded sales | Share of regional total | Leading genre |
| --- | ---: | ---: | --- |
| North America | 4,333.43 | 49.2% | Action |
| Europe | 2,409.12 | 27.3% | Action |
| Japan | 1,284.30 | 14.6% | Role-Playing |
| Other | 789.01 | 9.0% | Action |

North America accounts for nearly half of the combined regional sales. Action games lead in North America and Europe, while Role-Playing games lead in Japan.

Comparing sales totals across regions would favour larger markets such as North America. I therefore calculated each genre's share of sales within its own region. This makes it easier to compare how popular a genre is in each market.

### Sales by release year

Games released in 2008 account for the highest combined global sales. The dataset contains 1,428 records for that year and 1,431 for 2009, although the combined sales of the 2009 releases are lower.

The chart groups games by the year they were released. Sales of games released in 2008, for example, may have taken place in later years.

There is very little data after 2016: three releases in 2017, none in 2018 or 2019, and one in 2020. These years are marked separately on the chart because the data is too sparse to draw conclusions about the market during that period.

### Sales concentration

The combined global sales figure for the dataset is 8,820.36. The 164 best-selling releases account for 21.2% of this total, despite representing only about 1% of all records.

With such a large share of sales coming from a small number of games, it is worth looking at average sales per release as well as total sales.

## Power BI report

Download the [Power BI report](VGSales%20Report.pbix) and open it using Power BI Desktop. The report provides an interactive view of the sales data, with comparisons by platform, publisher, genre and region.

You can also run the Python scripts without Power BI to generate the summary tables and charts from the CSV.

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

The audit script checks the data, while `visualise.py` runs the analysis and saves the following tables and charts to `results/`.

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

All five Python tests passed on the full dataset. They cover file integrity, duplicate ranks, grouped sales totals and execution of the analysis. See the [GitHub Actions test run](https://github.com/LeonardLeo/Video-Games-Sales-Analysis/actions/runs/47646992335) and [numerical summary](docs/verified-summary.json). The Power BI report is outside the scope of these tests.

## Data limitations

The dataset contains historical game releases and sales figures, but no transaction dates, prices, costs or profit margins. It is useful for comparing the games it covers, rather than estimating current market share or revenue trends. The original data source, sales units and redistribution terms remain unconfirmed.
