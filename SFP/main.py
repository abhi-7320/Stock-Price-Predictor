import os
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
from datetime import datetime, timedelta
import requests

# Set a User-Agent to avoid being blocked by Yahoo Finance
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}

app = FastAPI(title="Stock Price Predictor API")

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def extract_price_series(df, column='Close'):
    """Robustly extracts a pandas Series from yfinance DataFrame, handling MultiIndex."""
    if df is None or df.empty:
        return None
    
    if column not in df.columns:
        # Check if it's a MultiIndex (Ticker, Attribute)
        if hasattr(df.columns, 'levels'):
            try:
                # Try to get the column regardless of the ticker level
                return df.xs(column, axis=1, level=1).iloc[:, 0]
            except:
                return None
        return None
    
    data = df[column]
    if isinstance(data, pd.DataFrame):
        return data.iloc[:, 0]
    return data

def manual_linear_regression(x, y):
    """Simple OLS implementation for y = mx + b"""
    n = len(x)
    if n < 2: return 0, (y[0] if n == 1 else 0)
    
    x_mean = sum(x) / n
    y_mean = sum(y) / n
    
    num = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
    den = sum((x[i] - x_mean)**2 for i in range(n))
    
    if abs(den) < 1e-10:
        return 0, y_mean # Horizontal line fallback
        
    m = num / den
    b = y_mean - m * x_mean
    return m, b

@app.get("/api/test")
async def test():
    return {"status": "ok", "message": "Backend is running!"}

@app.get("/api/predict/{ticker}")
async def predict_stock(ticker: str):
    ticker = ticker.strip().upper()
    print(f"[INFO] Predicting for ticker: {ticker}")
    
    try:
        # Fetch data for the last 1 year
        df = yf.download(ticker, period="1y", progress=False)
        
        prices_series = extract_price_series(df, 'Close')
        
        if prices_series is None or prices_series.empty or prices_series.isna().all():
            print(f"[WARN] No valid data found for ticker: {ticker}")
            raise HTTPException(status_code=404, detail=f"No price data found for '{ticker}'. Please check the symbol.")
            
        # Clean data: drop NaNs
        prices_series = prices_series.dropna()
        prices = prices_series.tolist()
        days = list(range(len(prices)))
        
        if len(prices) < 5:
            raise HTTPException(status_code=400, detail="Not enough historical data to make a reliable prediction.")
            
        # Train manual model
        m, b = manual_linear_regression(days, prices)
        
        # Predict the next day
        prediction = m * len(prices) + b
        
        # Prepare response data
        history = []
        for date, price in prices_series.items():
            history.append({
                "date": date.strftime("%Y-%m-%d"),
                "price": round(float(price), 2)
            })
            
        last_date = prices_series.index[-1]
        next_date = (last_date + timedelta(days=1)).strftime("%Y-%m-%d")
        
        return {
            "ticker": ticker,
            "current_price": round(float(prices[-1]), 2),
            "predicted_price": round(float(prediction), 2),
            "prediction_date": next_date,
            "trend": "up" if prediction > prices[-1] else "down",
            "history": history[-60:] # Return last 60 days for cleaner chart
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"[ERROR] Unexpected error for {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
