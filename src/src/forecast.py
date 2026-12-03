"""Holt-Winters (additive) forecasting in plain NumPy, plus a backtest vs a naive baseline."""
import numpy as np

def holt_winters(y, season=12, alpha=0.3, beta=0.05, gamma=0.2, horizon=6):
    y = np.asarray(y, float)
    level = y[:season].mean()
    trend = (y[season:2*season].mean() - y[:season].mean()) / season
    seas = list(y[:season] - level)
    fitted = []
    for i, v in enumerate(y):
        s = seas[i % season]
        fitted.append(level + trend + s)
        new_level = alpha*(v - s) + (1-alpha)*(level + trend)
        trend = beta*(new_level - level) + (1-beta)*trend
        seas[i % season] = gamma*(v - new_level) + (1-gamma)*s
        level = new_level
    fc = [level + (h+1)*trend + seas[(len(y)+h) % season] for h in range(horizon)]
    return np.array(fitted), np.array(fc)

def mape(a, f):
    a, f = np.asarray(a, float), np.asarray(f, float)
    return float(np.mean(np.abs((a - f) / a)) * 100)

def backtest(y, test=6, season=12):
    """Train on all but the last `test` months, compare Holt-Winters vs seasonal-naive."""
    y = np.asarray(y, float)
    train, actual = y[:-test], y[-test:]
    _, fc = holt_winters(train, season=season, horizon=test)
    naive = y[-test-season:-season]
    return {"holt_winters_mape": mape(actual, fc), "seasonal_naive_mape": mape(actual, naive)}
