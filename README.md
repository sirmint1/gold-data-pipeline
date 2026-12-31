

# Gold Market Data Pipeline

A Python-based data pipeline that collects daily gold futures data, loads it into Snowflake, transforms it using dbt, and presents the results in a Streamlit dashboard.

The project uses Yahoo Finance's `GC=F` ticker as its data source. New records are extracted incrementally, validated, and loaded into Snowflake. dbt then transforms the raw data into analytics models that are used by the dashboard.

The aim was to build an end-to-end pipeline that can be rerun without repeatedly downloading and loading the full historical dataset.

## Project objectives

- Extract daily gold futures price and volume data.
- Load new and updated records into Snowflake without creating duplicates.
- Validate data before loading it into the database.
- Use dbt to transform raw data into analytics models.
- Build a dashboard to explore gold price movements and market metrics.
- Log pipeline activity and errors.

## Key features

- **Incremental extraction:** Checks the latest date in Snowflake and retrieves data with a three-day overlap.
- **Data validation:** Checks for missing values, duplicate dates, invalid prices, and other data quality issues.
- **Snowflake ingestion:** Uses a temporary upload table and `MERGE` statement to update existing records and insert new ones.
- **dbt transformations:** Builds staging, intermediate, and mart models.
- **MFA support:** Uses Snowflake MFA authentication when required.
- **Interactive dashboard:** Displays price trends and calculated metrics using Streamlit and Plotly.
- **Logging:** Records pipeline activity and errors locally.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Pipeline orchestration |
| pandas | Data handling and validation |
| yfinance | Yahoo Finance data extraction |
| Snowflake | Data storage |
| dbt Core | Data transformation and testing |
| dbt-snowflake | Snowflake integration |
| Streamlit | Dashboard |
| Plotly | Interactive visualisations |
| python-dotenv | Environment configuration |

## Pipeline architecture

The pipeline follows an extract, load, transform, and visualise process.

```text
Yahoo Finance (GC=F)
        |
        v
incremental_extract_gold.py
        |
        v
data/gold_prices.csv
        |
        v
data_validation.py
        |
        v
load_gold.py
        |
        v
Snowflake RAW
GOLD_PRICES_RAW
        |
        v
dbt transformations
        |
        v
stg_gold_prices (view)
        |
        v
int_gold_returns (view)
        |
        v
mart_gold_analytics (table)
        |
        v
Snowflake ANALYTICS
MART_GOLD_ANALYTICS
        |
        v
Streamlit dashboard
```

`run_pipeline.py` coordinates the process by running extraction, Snowflake ingestion, and the dbt build in sequence. If a step fails, execution stops.

## Data extraction and loading

The project includes two extraction scripts:

- `extract_gold.py` downloads approximately one year of historical gold futures data. It is a standalone script and is not used by the main pipeline.
- `incremental_extract_gold.py` is used by the main pipeline. It checks the latest date in Snowflake before requesting new data.

If the raw table is empty, the incremental script retrieves approximately one year of data. Otherwise, it starts three days before the latest recorded date. This overlap helps capture updates to recent records.

The extracted data is saved to `data/gold_prices.csv`. Existing records are combined with the new data, duplicate dates are resolved, and the final dataset is sorted by date.

Before loading, `data_validation.py` checks the dataset for:

- Missing columns and null values.
- Duplicate dates and invalid dates.
- Zero or negative OHLC prices.
- High prices below low prices.
- Open or close prices outside the daily high-low range.
- Negative trading volume and future dates.

Invalid data prevents the load from proceeding and is logged.

`load_gold.py` uploads the validated CSV into a temporary Snowflake table called `GOLD_UPLOAD`. A `MERGE` statement then updates matching dates and inserts new ones into:

```text
GOLD_MARKET_DB.RAW.GOLD_PRICES_RAW
```

Using `DATE` as the matching key allows the pipeline to be rerun without creating duplicate trading dates.

## Snowflake and dbt transformations

The Snowflake database uses two schemas:

- **RAW:** Stores the source data in `GOLD_PRICES_RAW`.
- **ANALYTICS:** Contains the transformed models created by dbt.

The dbt project is located in `gold_analytics/` and contains three models.

| Model | Materialisation | Purpose |
|---|---|---|
| `stg_gold_prices` | View | Standardises raw column names and prepares the data. |
| `int_gold_returns` | View | Calculates daily and cumulative returns using SQL window functions. |
| `mart_gold_analytics` | Table | Adds moving averages, rolling volatility, and drawdown metrics. |

The staging model also includes selected data quality tests, such as uniqueness and non-null checks.

The mart model calculates:

- 20-day moving average.
- 50-day moving average.
- 20-day annualised rolling volatility.
- Running peak closing price.
- Drawdown from the running peak.

Rolling volatility uses the sample standard deviation of daily returns over a 20-day window, annualised using the square root of 252 trading days.

The final model is stored in:

```text
GOLD_MARKET_DB.ANALYTICS.MART_GOLD_ANALYTICS
```

`run_gold_build.py` executes the dbt build, including the upstream models required by the final mart.

## Streamlit dashboard

The dashboard uses Streamlit and Plotly to query the final analytics table in Snowflake. It prompts for an MFA code before loading data.

It includes:

- Latest closing price, daily return, and cumulative return.
- 20-day rolling volatility.
- Closing prices with 20-day and 50-day moving averages.
- Daily and cumulative return charts.
- Historical rolling volatility and drawdown charts.
- An expandable table showing the underlying analytics data.

Query results are cached for five minutes to reduce repeated database requests.

### Dashboard screenshots

**Dashboard overview**

![Dashboard overview](screenshots/dashboard_pic_1.png)

**Additional dashboard view**

![Dashboard additional view](screenshots/dashboard_pic_2.png)

**dbt model lineage**

![dbt lineage](screenshots/dbt_lineage.png)

## Project structure

The project is organised into separate scripts for each stage of the pipeline.

```text
gold_data_pipeline/
│
├── .env.example                  # Example environment configuration
├── .gitignore                    # Files excluded from Git
├── requirements.txt              # Python dependencies
│
├── data_validation.py            # Data quality checks
├── extract_gold.py               # Historical data extraction
├── incremental_extract_gold.py   # Incremental data extraction
├── load_gold.py                  # Snowflake ingestion
├── logger_config.py              # Logging configuration
├── run_pipeline.py               # Main pipeline orchestration
├── run_gold_build.py              # dbt build execution
├── streamlit_dashboard.py        # Dashboard application
│
├── test_snowflake.py             # Snowflake connection test
├── test_yfinance.py              # Yahoo Finance connection test
│
├── data/                         # Local CSV data
├── logs/                         # Pipeline logs
├── screenshots/                  # Project screenshots
│
└── gold_analytics/               # dbt project
    ├── dbt_project.yml
    └── models/
        ├── staging/
        │   ├── sources.yml
        │   ├── schema.yml
        │   └── stg_gold_prices.sql
        │
        ├── intermediate/
        │   └── int_gold_returns.sql
        │
        └── marts/
            └── mart_gold_analytics.sql
```

## Getting started

### Prerequisites

- Python.
- A Snowflake account with the necessary database permissions.
- Snowflake username, password, and access to MFA authentication.
- Git, if cloning the repository.

### 1. Clone the repository

```bash
git clone <repository-url>
cd gold_data_pipeline
```

### 2. Create a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure Snowflake credentials

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your Snowflake connection details:

```env
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=GOLD_MARKET_DB
SNOWFLAKE_SCHEMA=RAW
SNOWFLAKE_ROLE=your_role
```

Keep `.env` local. It contains credentials and should not be committed to Git.

### 5. Configure dbt

Create a dbt profile at `~/.dbt/profiles.yml`:

```yaml
gold_analytics:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PASSWORD') }}"
      role: "{{ env_var('SNOWFLAKE_ROLE') }}"
      database: "{{ env_var('SNOWFLAKE_DATABASE') }}"
      warehouse: "{{ env_var('SNOWFLAKE_WAREHOUSE') }}"
      schema: ANALYTICS
      threads: 4
      authenticator: username_password_mfa
```

The profile name must match the dbt project configuration.

### 6. Run the pipeline

From the project root:

```bash
python run_pipeline.py
```

The script runs extraction, validation, Snowflake ingestion, and the dbt build. You will be prompted for MFA codes during the relevant authentication steps.

### 7. Launch the dashboard

After the pipeline completes:

```bash
python -m streamlit run streamlit_dashboard.py
```

Enter the requested MFA code in the sidebar to load the dashboard.

## Running individual components

Each component can also be run separately:

```bash
python test_yfinance.py
python test_snowflake.py
python incremental_extract_gold.py
python load_gold.py
python run_gold_build.py
```

To launch the dashboard independently:

```bash
python -m streamlit run streamlit_dashboard.py
```

## Logging

`logger_config.py` configures logging across the pipeline. Activity and errors are written to `logs/pipeline.log` and displayed in the terminal.

This makes it easier to follow execution and identify issues during extraction, validation, and loading. dbt also maintains its own logs and generated files.

## Scope and future improvements

The project currently runs locally and is started manually. It does not yet include automated scheduling, CI/CD, or a deployed dashboard.

Possible improvements include:

- Scheduling daily pipeline execution.
- Expanding dbt tests and documentation.
- Adding monitoring and failure alerts.
- Introducing CI/CD checks.
- Deploying the dashboard for wider access.

## Author

Tate Maduku.