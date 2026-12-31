
import yfinance as yf
import pandas as pd
import snowflake.connector
import os

from datetime import date, datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

from logger_config import setup_logger


load_dotenv()

logger = setup_logger("incremental_extract")

DATA_FILE = Path("data/gold_prices.csv")


def extract_gold_prices():

    passcode = input("Enter your Snowflake MFA code: ")

    # Connect to Snowflake
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        passcode=passcode,
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
        role=os.getenv("SNOWFLAKE_ROLE")
    )

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT MAX(DATE)
            FROM GOLD_MARKET_DB.RAW.GOLD_PRICES_RAW
        """)

        latest_date = cursor.fetchone()[0]

    finally:
        cursor.close()
        conn.close()

    # Determine extraction start date
    if latest_date is None:
        start_date = date.today() - timedelta(days=365)

    else:
        if isinstance(latest_date, datetime):
            latest_date = latest_date.date()

        start_date = latest_date - timedelta(days=3)

    logger.info("Extracting data from %s", start_date)

    # Download data
    gold = yf.download(
        "GC=F",
        start=start_date,
        end=date.today() + timedelta(days=1),
        interval="1d",
        auto_adjust=False,
        progress=False
    )

    if gold.empty:
        logger.warning("Yahoo Finance returned no data.")
        return

    # Flatten columns
    if isinstance(gold.columns, pd.MultiIndex):
        gold.columns = gold.columns.get_level_values(0)

    gold = gold.reset_index()

    gold["Date"] = pd.to_datetime(
        gold["Date"],
        errors="coerce"
    ).dt.date

    # Ensure required numeric columns
    price_columns = ["Open", "High", "Low", "Close"]

    for column in price_columns:
        gold[column] = pd.to_numeric(
            gold[column],
            errors="coerce"
        )

    # Remove incomplete or invalid records
    invalid = (
        gold["Date"].isna()
        | gold[price_columns].isna().any(axis=1)
        | gold[price_columns].le(0).any(axis=1)
        | (gold["High"] < gold["Low"])
        | (gold["Open"] < gold["Low"])
        | (gold["Open"] > gold["High"])
        | (gold["Close"] < gold["Low"])
        | (gold["Close"] > gold["High"])
    )

    if invalid.any():
        logger.warning(
            "Skipping %s incomplete or invalid records.",
            invalid.sum()
        )

    gold = gold.loc[~invalid].copy()

    if gold.empty:
        logger.warning(
            "No valid records available. Existing CSV preserved."
        )
        return

    # Create data directory
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Preserve previous data if available
    if DATA_FILE.exists():
        previous = pd.read_csv(DATA_FILE)

        previous["Date"] = pd.to_datetime(
            previous["Date"]
        ).dt.date

        gold = pd.concat(
            [previous, gold],
            ignore_index=True
        )

    # Remove duplicate dates
    gold = gold.drop_duplicates(
        subset=["Date"],
        keep="last"
    )

    gold = gold.sort_values("Date")

    # Save data
    gold.to_csv(DATA_FILE, index=False)

    logger.info(
        "Extraction successful. %s records saved.",
        len(gold)
    )

    logger.info("CSV location: %s", DATA_FILE.resolve())


if __name__ == "__main__":
    extract_gold_prices()
