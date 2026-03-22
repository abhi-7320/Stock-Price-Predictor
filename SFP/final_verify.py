import sys
import os
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock

# Add current dir to path to import main
sys.path.append(os.getcwd())
import main

def test_backend_robustness():
    print("Testing Backend Robustness...")
    
    # Test Case 1: MultiIndex DataFrame
    print("\n[Case 1] MultiIndex DataFrame (New yfinance behavior)")
    mock_df = pd.DataFrame({
        ('AAPL', 'Close'): [150.0, 152.0, 151.0, 153.0, 155.0, 154.0, 156.0],
        ('AAPL', 'Open'): [149.0, 151.0, 150.0, 152.0, 154.0, 153.0, 155.0]
    }, index=pd.date_range(start='2023-01-01', periods=7))
    mock_df.columns = pd.MultiIndex.from_tuples(mock_df.columns)
    
    with patch('yfinance.download', return_value=mock_df):
        try:
            from fastapi import HTTPException
            import asyncio
            
            async def run_test():
                result = await main.predict_stock("AAPL")
                print(f"Result Ticker: {result['ticker']}")
                print(f"Current Price: {result['current_price']}")
                print(f"Prediction: {result['predicted_price']}")
                print(f"History Length: {len(result['history'])}")
                print("SUCCESS")
            
            asyncio.run(run_test())
        except Exception as e:
            print(f"FAILED Case 1: {e}")

    # Test Case 2: Standard DataFrame
    print("\n[Case 2] Standard DataFrame")
    mock_df_std = pd.DataFrame({
        'Close': [100.0, 101.0, 102.0, 103.0, 104.0, 105.0],
        'Open': [99.0, 100.0, 101.0, 102.0, 103.0, 104.0]
    }, index=pd.date_range(start='2023-01-01', periods=6))
    
    with patch('yfinance.download', return_value=mock_df_std):
        try:
            import asyncio
            async def run_test_std():
                result = await main.predict_stock("TSLA")
                print(f"Result Ticker: {result['ticker']}")
                print("SUCCESS")
            asyncio.run(run_test_std())
        except Exception as e:
            print(f"FAILED Case 2: {e}")

if __name__ == "__main__":
    test_backend_robustness()
