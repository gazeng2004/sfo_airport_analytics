# SFO Airport Data Pipeline
An end to end ELT pipeline that scrapes SFO's published traffic statistics, load them into snowflake, and models them with dbt into star schemas fro analysis 
## Architecture
```mermaid
flowchart LR
    A[SFO Website] -->|scrape| B[Python Scraper]
    B -->|parse| C[CSV Files]
    C -->|load| D[(Snowflake RAW)]
    D -->|dbt staging| E[Staging Models]
    E -->|dbt marts| F[Monthly Star Schema]
    E -->|dbt marts| G[Yearly Star Schema]
```
## Architecture
1. **Extract:** a Python scraper pulls SFO's published traffic statistics reports.
2. **Transform to CSV:** raw files are parsed into clean CSVs in `data/processed/`.
3. **Load:** CSVs are loaded into Snowflake raw tables (`MONTHLY_STATISTICS`, `FYTD_STATISTICS`).
4. **Transform (dbt):** staging models clean and type the data (trimming, casting numbers and dates, combining parent/child metric names).
5. **Model:** two star schemas, one at monthly grain and one at yearly grain, are built for analysis.

## Tech Stack 
Python, pandas, Snowflake, dbt
## Data Sources 
Data comes from SFO's publicly available **Air Traffic Statistics** reports,
published by San Francisco International Airport at [https://www.flysfo.com/about/media/facts-statistics/air-traffic-statistics]. 
Pull data from years 2026 to 2010.

| Report | Contents | Update frequency |
|--------|----------|------------------|
| Monthly statistics | Passengers, cargo, aircraft operations by month | Monthly |
| FYTD statistics | Fiscal year-to-date totals for the same metrics | Monthly |

**Format:** reports are published as [PDF / HTML tables / Excel], with metrics
grouped under parent categories (e.g. a parent like "Passengers" with child
metrics like "Domestic" and "International").

**Extraction:** a Python scraper in `scraper/` finds the latest report links,
downloads the files, and parses them into CSVs in `data/processed/`. Each row is
tagged with `Report_Date` and `Source_File` so every value can be traced back
to its original report.

**Known quirks:**
- Metric names are hierarchical, so the `Parent` column is combined into
  `METRIC_RAW` during staging.
- Numbers arrive as text with thousands separators and are cast in dbt.
- Report layouts can change over time, so `extraction_validation.csv` checks the
  parsed output.
## Data Model 
```mermaid
erDiagram
    DIM_DATE ||--o{ FCT_STATISTICS : report_date
    DIM_METRIC ||--o{ FCT_STATISTICS : metric_key

    DIM_DATE {
        date report_date PK
        int report_year
        int report_month
        string month_name
        int calendar_quarter
        int fiscal_year
    }

    DIM_METRIC {
        string metric_key PK
        string metric_name
        string parent_category
        boolean is_mapped
    }

    FCT_STATISTICS {
        string metric_key FK
        date report_date FK
        number current_value
        string source_file
    }
```
