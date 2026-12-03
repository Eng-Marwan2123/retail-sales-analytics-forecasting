import sqlite3, pathlib, json
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from forecast import holt_winters, backtest

ROOT = pathlib.Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT/"data/retail.db")
q = lambda s: pd.read_sql(s, con)
monthly = q("SELECT substr(date,1,7) AS month, SUM(revenue) AS revenue FROM sales GROUP BY month ORDER BY month")
city = q("SELECT st.city, SUM(s.revenue) AS revenue FROM sales s JOIN stores st USING(store_id) GROUP BY st.city ORDER BY revenue DESC")
cat = q("SELECT p.category, SUM(s.revenue) AS revenue FROM sales s JOIN products p USING(product_id) GROUP BY p.category")
yoy = q("WITH y AS (SELECT substr(date,1,4) AS yr, SUM(revenue) AS rev FROM sales GROUP BY yr) SELECT yr, rev, ROUND(100.0*(rev-LAG(rev) OVER (ORDER BY yr))/LAG(rev) OVER (ORDER BY yr),1) AS yoy_pct FROM y")

y = monthly.revenue.values
fitted, fc = holt_winters(y, horizon=6)
bt = backtest(y)
fut = pd.period_range(monthly.month.iloc[-1], periods=7, freq="M")[1:].astype(str)
plt.rcParams["svg.fonttype"] = "none"
plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(monthly.month, y/1e6, label="Actual", color="#1f4e79", lw=2)
ax.plot(list(fut), fc/1e6, label="Forecast (Holt-Winters)", color="#d9822b", lw=2, ls="--", marker="o")
ax.set_xticks(range(0, len(monthly)+6, 4)); ax.set_xticklabels((list(monthly.month)+list(fut))[::4], rotation=45)
ax.set_ylabel("Revenue (million EGP, synthetic)"); ax.set_title("Monthly revenue and 6-month forecast"); ax.legend()
fig.tight_layout(); fig.savefig(ROOT/"assets/forecast.svg"); plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
axs[0].barh(city.city[::-1], city.revenue[::-1]/1e6, color="#2e7d6b"); axs[0].set_title("Revenue by city (M EGP)")
axs[1].pie(cat.revenue, labels=cat.category, autopct="%1.0f%%", colors=["#1f4e79","#d9822b","#2e7d6b","#8b5e9b"]); axs[1].set_title("Revenue by category")
fig.tight_layout(); fig.savefig(ROOT/"assets/breakdown.svg"); plt.close(fig)

res = {"yoy": yoy.to_dict("records"), "backtest_mape": bt, "top_city": city.city.iloc[0],
       "forecast_next_6m_M_EGP": [round(v/1e6, 2) for v in fc]}
(ROOT/"assets/results.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
