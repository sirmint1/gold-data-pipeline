
import pandas as pd
from datetime import date

from logger_config import setup_logger

logger = setup_logger("data_validation")


def validate_gold_prices(df):

    required_columns = [
        "Date",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    # Check required columns
    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Check for empty dataset
    if df.empty:
        raise ValueError("Gold price dataset is empty")

    # Check missing values
    if df[required_columns].isnull().any().any():
        missing = df[required_columns].isnull().sum()
        logger.error("Missing values detected:\n%s", missing)

        raise ValueError("Missing values detected")

    # Check duplicate dates
    if df["Date"].duplicated().any():
        duplicates = df[df["Date"].duplicated(keep=False)]

        logger.error(
            "Duplicate dates detected:\n%s",
            duplicates.to_string(index=False)
        )

        raise ValueError("Duplicate dates detected")

    # Check positive prices
    price_columns = ["Open", "High", "Low", "Close"]

    invalid_prices = df[df[price_columns].le(0).any(axis=1)]

    if not invalid_prices.empty:
        logger.error(
            "Invalid price records detected:\n%s",
            invalid_prices.to_string(index=False)
        )

        raise ValueError(
            f"Invalid gold prices detected in "
            f"{len(invalid_prices)} rows"
        )

    # Check high and low price consistency
    invalid_high_low = df[df["High"] < df["Low"]]

    if not invalid_high_low.empty:
        logger.error(
            "Invalid high/low records:\n%s",
            invalid_high_low.to_string(index=False)
        )

        raise ValueError("High price is below low price")

    # Check open and close price consistency
    for column in ["Open", "Close"]:

        invalid_range = df[
            (df[column] < df["Low"]) |
            (df[column] > df["High"])
        ]

        if not invalid_range.empty:
            logger.error(
                "Invalid %s price records:\n%s",
                column,
                invalid_range.to_string(index=False)
            )

            raise ValueError(f"Invalid {column} price")

    # Check volume
    invalid_volume = df[df["Volume"] < 0]

    if not invalid_volume.empty:
        logger.error(
            "Negative volume records:\n%s",
            invalid_volume.to_string(index=False)
        )

        raise ValueError("Negative volume detected")

    # Check dates
    dates = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    if dates.isnull().any():
        raise ValueError("Invalid date values detected")

    if (dates.dt.date > date.today()).any():
        raise ValueError("Future dates detected")

    # Validation successful
    logger.info(
        "Gold price validation passed: %s rows checked",
        len(df)
    )

    return True
