import yfinance as yf

gold = yf.download(
    "GC=F",
    period="1mo",
    interval="1d",
    auto_adjust=False
)

print(gold.tail())
print("Number of records:", len(gold))

