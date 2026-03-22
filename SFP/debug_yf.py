import yfinance as yf
import pandas as pd

try:
    print(f"yfinance version: {yf.__version__}")
    ticker = "AAPL"
    df = yf.download(ticker, period="1mo", progress=False)
    print(f"Columns: {df.columns}")
    
    if 'Close' in df.columns:
        prices = df['Close']
        print(f"Type of df['Close']: {type(prices)}")
        if isinstance(prices, pd.DataFrame):
            print("It's a DataFrame!")
            # Convert to Series
            prices_series = prices.iloc[:, 0]
            print(f"Converted to Series. Length: {len(prices_series)}")
            print(f"First few prices: {prices_series.head().tolist()}")
        else:
            print("It's already a Series.")
            print(f"First few prices: {prices.head().tolist()}")
except Exception as e:
    print(f"Error occurred: {e}")
