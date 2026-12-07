# Video Game Sales Analysis

I built a Power BI report to explore sales of video games released between 1980 and 2020. I wanted to know which platforms, publishers and genres sold the most, and how those results differed across regions. I also used Python to check the data and reproduce the calculations independently of Power BI.

![Regional sales mix of the eight leading platforms](docs/market-composition.svg)

## What I found

The PlayStation 2 leads the dataset with recorded global sales of 1,233.46, followed by the Xbox 360 (969.61) and PlayStation 3 (949.35). The regional breakdown is quite different for each platform. Japan accounts for a much larger part of Nintendo DS and PlayStation sales than Xbox 360 sales.

| Region | Recorded sales | Share of regional total | Leading genre |
| --- | ---: | ---: | --- |
| North America | 4,333.43 | 49.2% | Action |
| Europe | 2,409.12 | 27.3% | Action |
| Japan | 1,284.30 | 14.6% | Role-playing |
| Other | 789.01 | 8.9% | Action |

Nintendo has the highest publisher total at 1,784.43, roughly one fifth of all recorded global sales. Action is the largest genre overall, but role-playing games lead in Japan. To compare genres across markets of different sizes, I calculated each genre's percentage of sales within its own region.

The 164 highest-selling game-platform records account for 21.2% of global sales. Releases from 2008 have the highest combined total. This is a comparison by release year, not by the date a game was sold. Only four records appear after 2016, so the later years are too sparse for meaningful trend comparisons.

## Data

The [CSV](data/video_game_sales_powerbi_export.csv) contains 16,327 records, covering 11,360 distinct titles, 31 platforms and 12 genres. A game released on two platforms has separate records. I kept those records separate when calculating sales per release.

I checked the file fingerprint, missing values, duplicate ranks, release years and sales figures. There were no exact duplicate rows or duplicate ranks. One title-platform-year combination is repeated; both records are retained because the source does not establish that they are duplicates.

Publisher names are used as recorded. Unknown publishers are included in the overall sales totals. The sum of the regional fields occasionally differs from the recorded global figure by 0.01 or 0.02, so I use the regional sum for regional percentages and `Global_Sales` for worldwide comparisons.

The original provider and sales units are not documented. The figures are therefore reported in the source units, not as revenue. There are no transaction dates, prices or profit figures.

## Power BI and Python

Download the [Power BI report](VGSales%20Report.pbix) to explore the interactive comparisons in Power BI Desktop. The report lets you switch between release-year, genre, platform and publisher comparisons, select a sales region and filter by game title.

![Original Power BI sales report with Japan selected and releases grouped by year band](img1.png)

*Original Power BI report: Japanese sales grouped by release period. The [annual view](img2.png) shows individual release years.*

The Python visualisations include the platform market composition shown above, release-year totals, leading genres and platforms, and a regional genre comparison.

Run the Python analysis using Python 3.11:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python data_audit.py
python visualise.py
```

The scripts write their output to `results/`:

| Output | Contents |
| --- | --- |
| `audit.json`, `summary.json` | Data checks and findings |
| `genres.csv`, `platforms.csv`, `publishers.csv` | Sales totals and averages |
| `release_cohorts.csv`, `top_releases.csv` | Release-year totals and highest-selling records |
| `regional_genre_shares.csv` | Genre share by region |
| `portfolio_overview.png` | Regional shares and leading platform sales mix |
| `release_cohorts.png`, `market_breakdown.png`, `regional_preferences.png` | Additional sales comparisons |

The [numerical summary](docs/verified-summary.json) contains the sales totals and data checks. The [Python tests](https://github.com/LeonardLeo/Global-Video-Game-Sales-Analysis/actions/runs/47649382204) cover the source file and the underlying calculations, not the Power BI report.
