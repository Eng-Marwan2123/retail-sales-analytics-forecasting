"""Generate a synthetic multi-store retail dataset (SYNTHETIC, not real company data)."""
import numpy as np, pandas as pd, sqlite3, pathlib

rng = np.random.default_rng(42)
ROOT = pathlib.Path(__file__).resolve().parents[1]
stores = pd.DataFrame({
    "store_id": range(1, 7),
    "city": ["Alexandria", "Cairo", "Giza", "Mansoura", "Tanta", "Aswan"],
    "size_factor": [1.2, 1.6, 1.3, 0.8, 0.7, 0.5],
})
products = pd.DataFrame({
    "product_id": range(1, 13),
    "category": ["Electronics"]*3 + ["Grocery"]*3 + ["Clothing"]*3 + ["Home"]*3,
    "product": ["Phone", "Headphones", "Charger", "Rice 5kg", "Olive oil", "Tea box",
                "T-shirt", "Jeans", "Jacket", "Lamp", "Cushion", "Kettle"],
    "unit_price": [9500, 1200, 250, 180, 320, 90, 350, 780, 1400, 420, 160, 560],
})
days = pd.date_range("2023-01-01", "2025-12-31", freq="D")
rows = []
for d in days:
    # trend + yearly season + weekend lift + Ramadan-like spring bump + Nov sale
    t = (d - days[0]).days / 365
    season = 1 + 0.15*np.sin(2*np.pi*(d.dayofyear-80)/365)
    weekend = 1.25 if d.dayofweek in (4, 5) else 1.0
    promo = 1.6 if (d.month == 11 and d.day >= 20) else 1.0
    for _, s in stores.iterrows():
        for _, p in products.iterrows():
            base = 4 * s.size_factor * (1 + 0.12*t)
            if p.category == "Grocery": base *= 3
            if p.category == "Electronics": base *= 0.5
            lam = base * season * weekend * promo
            q = rng.poisson(lam)
            if q:
                rows.append((d.date().isoformat(), s.store_id, p.product_id, q, q*p.unit_price))
sales = pd.DataFrame(rows, columns=["date", "store_id", "product_id", "quantity", "revenue"])
(ROOT/"data").mkdir(exist_ok=True)
sales.to_csv(ROOT/"data/sales.csv", index=False)
con = sqlite3.connect(ROOT/"data/retail.db")
sales.to_sql("sales", con, if_exists="replace", index=False)
stores.to_sql("stores", con, if_exists="replace", index=False)
products.to_sql("products", con, if_exists="replace", index=False)
con.close()
print(len(sales), "rows")
