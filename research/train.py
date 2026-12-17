"""Experimental next-session return forecasting. Not investment advice."""
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import TimeSeriesSplit

def run(ticker):
    raw = yf.download(ticker, period="5y", auto_adjust=True, progress=False)
    if raw.empty:
        raise ValueError("No market data returned")
    close = raw["Close"].squeeze().dropna()
    # Conservative: never consume the current exchange-date bar.
    today = datetime.now(ZoneInfo("America/New_York")).date()
    close = close[close.index.date < today]
    ret = close.pct_change()
    x = pd.DataFrame({"return_1": ret, "return_5": close.pct_change(5),
        "return_20": close.pct_change(20), "volatility": ret.rolling(20).std(),
        "ma_ratio": close / close.rolling(20).mean() - 1})
    data = x.assign(target=ret.shift(-1)).dropna()
    if len(data) < 300:
        raise ValueError("Insufficient observations")
    X, y = data.drop(columns="target"), data.target
    split = int(len(data)*.8)
    # Previously inspected history is development data, not a final holdout.
    model = HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=7, l2_regularization=1, random_state=42)
    predictions, directions = [], []
    for i in range(split, len(y)):
        # Purge the preceding row: its target uses the current feature date.
        train_x, train_y = X.iloc[:i-1], y.iloc[:i-1]
        model.fit(train_x, train_y)
        predictions.append(model.predict(X.iloc[i:i+1])[0])
        directions.append(int((train_y > 0).sum() >= (train_y <= 0).sum()))
    test_y = y.iloc[split:]
    pred = np.asarray(predictions)
    baseline = np.zeros(len(test_y))
    majority_accuracy = float(np.mean(np.asarray(directions) == (test_y.to_numpy() > 0)))
    model.fit(X, y)
    latest = x.dropna().iloc[[-1]]
    return {"ticker": ticker, "last_adjusted_close": float(close.iloc[-1]),
        "data_date": str(close.index[-1].date()), "development_walk_forward_sessions": len(test_y), "final_holdout_status": "not evaluated; prospective data required", "majority_direction_accuracy": majority_accuracy,
        "model_mae": float(mean_absolute_error(test_y,pred)),
        "zero_return_baseline_mae": float(mean_absolute_error(test_y,baseline)),
        "direction_accuracy": float(np.mean((pred > 0)==(test_y.to_numpy() > 0))),
        "experimental_next_session_return": float(model.predict(latest)[0]),
        "source": "Yahoo Finance via yfinance; delayed/end-of-day adjusted data",
        "warning": "Experimental forecast; not a trading recommendation."}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ticker", default="SPY")
    args = p.parse_args()
    print(json.dumps(run(args.ticker), indent=2))
