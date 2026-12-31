
import os
import pandas as pd
import snowflake.connector
from pathlib import Path
from dotenv import load_dotenv
from data_validation import validate_gold_prices


def load_gold():
    
    load_dotenv()

    file_path = Path("data/gold_prices.csv")

    if not file_path.exists():
        print("No gold price file found. Nothing to load.")
        return

    gold = pd.read_csv(file_path)

    if gold.empty:
        print("No new gold price records to load.")
        return

    # Validate extracted data before loading into Snowflake
    validate_gold_prices(gold)

   # Request MFA code
    passcode = input("Enter your Snowflake MFA code: ")

    # Connect to Snowflake and get the latest date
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

        rows = list(gold[
            ["Date", "Open", "High", "Low", "Close", "Volume"]
        ].itertuples(index=False, name=None))

        cursor.execute("""
            CREATE OR REPLACE TEMPORARY TABLE GOLD_UPLOAD (
                DATE DATE,
                OPEN FLOAT,
                HIGH FLOAT,
                LOW FLOAT,
                CLOSE FLOAT,
                VOLUME NUMBER
            )
        """)

        cursor.executemany("""
            INSERT INTO GOLD_UPLOAD
            VALUES (%s, %s, %s, %s, %s, %s)
        """, rows)

        cursor.execute("""
            MERGE INTO GOLD_MARKET_DB.RAW.GOLD_PRICES_RAW target
            USING GOLD_UPLOAD source
            ON target.DATE = source.DATE

            WHEN MATCHED THEN UPDATE SET
                target.OPEN = source.OPEN,
                target.HIGH = source.HIGH,
                target.LOW = source.LOW,
                target.CLOSE = source.CLOSE,
                target.VOLUME = source.VOLUME

            WHEN NOT MATCHED THEN INSERT
                (DATE, OPEN, HIGH, LOW, CLOSE, VOLUME)
            VALUES
                (source.DATE, source.OPEN, source.HIGH,
                 source.LOW, source.CLOSE, source.VOLUME)
        """)

        conn.commit()

        print(f"Successfully loaded {len(rows)} records into Snowflake.")

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    load_gold()
