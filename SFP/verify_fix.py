import pandas as pd
import numpy as np

def test_fix(close_data):
    print(f"Testing with type: {type(close_data)}")
    
    # Logic from main.py
    if hasattr(close_data, 'iloc'): 
        if isinstance(close_data, pd.DataFrame):
            print("Detected DataFrame, extracting first column...")
            close_data = close_data.iloc[:, 0]
    
    try:
        prices = close_data.tolist()
        print(f"Success! List length: {len(prices)}")
        print(f"First 3 values: {prices[:3]}")
    except Exception as e:
        print(f"FAILED: {e}")

# Case 1: Series (Old/Normal yfinance)
print("\n--- Testing Case 1: Series ---")
s = pd.Series([100.0, 101.0, 102.0], name="Close")
test_fix(s)

# Case 2: DataFrame with MultiIndex columns (New yfinance behavior)
print("\n--- Testing Case 2: MultiIndex DataFrame ---")
df = pd.DataFrame({
    ('AAPL', 'Close'): [150.0, 151.0, 152.0],
    ('AAPL', 'Open'): [149.0, 150.0, 151.0]
})
# After df['Close'], it might look like this if selected via level:
close_df = pd.DataFrame({'AAPL': [150.0, 151.0, 152.0]})
test_fix(close_df)

# Case 3: Specifically MultiIndex sub-selection
print("\n--- Testing Case 3: MultiIndex specific sub-selection ---")
# df['Close'] on a multiindex often returns a DF if it contains multiple tickers
# but even for one ticker, some versions return a DF with the ticker as the column name.
test_fix(close_df)
