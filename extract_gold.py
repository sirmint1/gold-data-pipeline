## Extract historical gold price data using yfinance and save it as a CSV file

import pandas as pd
import yfinance as yf
from pathlib import Path

def extract_gold():
    ticker = "GC=F" # Ticker for gold
    
    gold = yf.download(
        ticker,
        period="1y",
        interval="1d",
        auto_adjust=False
    ) # Extract historical gold price data

    gold = gold.reset_index() # Convert the index into a regular column

    if isinstance(gold.columns, pd.MultiIndex):
        gold.columns = gold.columns.get_level_values(0) 

    Path("data").mkdir(exist_ok=True) # Create a data directory

    gold.to_csv("data/gold_prices.csv", index=False)


# print(gold.head())

# print("\nDataset information:")
# print(gold.info())

# print("\nDataset shape:")
# print(gold.shape)

# print("\nCSV successfully saved!")
