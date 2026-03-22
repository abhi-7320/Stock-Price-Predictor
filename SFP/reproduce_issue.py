import yfinance as yf
import pandas as pd

ticker = "AAPL"
df = yf.download(ticker, period="1y", progress=False)

print(f"Type of df: {type(df)}")
print(f"Columns: {df.columns}")
print(f"Shape: {df.shape}")

try:
    prices = df['Close']
    print(f"Type of df['Close']: {type(prices)}")
    if isinstance(prices, pd.DataFrame):
        print("df['Close'] is a DataFrame!")
        print(f"Columns in df['Close']: {prices.columns}")
    else:
        print("df['Close'] is a Series.")
    
    # Try the problematic call
    prices_list = prices.tolist()
    print("Successfully called .tolist()")
except Exception as e:
    print(f"Error: {e}")
