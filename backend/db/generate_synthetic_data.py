import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import text
from backend.db.postgres import engine

np.random.seed(42)
random.seed(42)

PRODUCTS = {
    "Electronics": [
        ("Laptop Pro", 70000, 95000), ("Phone X", 35000, 55000),
        ("Monitor 4K", 22000, 35000), ("Wireless Earbuds", 3000, 8000),
        ("Tablet Air", 25000, 40000)
    ],
    "Furniture": [
        ("Desk Chair", 8000, 18000), ("Standing Desk", 15000, 28000),
        ("Bookshelf", 5000, 12000), ("Sofa Set", 30000, 60000),
        ("Dining Table", 18000, 35000)
    ],
    "Home Appliances": [
        ("Microwave Oven", 6000, 14000), ("Air Purifier", 8000, 20000),
        ("Vacuum Cleaner", 5000, 15000), ("Coffee Maker", 3000, 9000)
    ],
    "Fitness Equipment": [
        ("Treadmill", 25000, 50000), ("Yoga Mat", 800, 2000),
        ("Dumbbell Set", 3000, 9000), ("Resistance Bands", 500, 1500)
    ],
}

def seasonal_multiplier(month: int) -> float:
    # Festive season ramp-up (Oct-Dec), post-holiday dip in Feb
    multipliers = {1: 0.9, 2: 0.75, 3: 0.85, 4: 0.9, 5: 0.95, 6: 1.0,
                   7: 1.0, 8: 0.95, 9: 1.05, 10: 1.2, 11: 1.35, 12: 1.4}
    return multipliers[month]

def generate_synthetic_sales(start_date="2024-01-01", end_date="2024-12-31", base_daily_transactions=2):
    rows = []
    current = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    while current <= end:
        season_mult = seasonal_multiplier(current.month)
        is_weekend = current.weekday() >= 5
        n_transactions = np.random.poisson(base_daily_transactions * season_mult)

        for _ in range(n_transactions):
            category = random.choice(list(PRODUCTS.keys()))
            product, low, high = random.choice(PRODUCTS[category])

            category_mult = season_mult
            if is_weekend and category in ("Furniture", "Fitness Equipment"):
                category_mult *= 1.3
            elif not is_weekend and category == "Electronics":
                category_mult *= 1.1

            unit_price = np.random.uniform(low, high)
            quantity = int(np.random.randint(1, 6))
            revenue = round(unit_price * quantity * category_mult, 2)

            rows.append({
                "product": product,
                "category": category,
                "revenue": revenue,
                "quantity": quantity,
                "sale_date": current.strftime("%Y-%m-%d")
            })

        current += timedelta(days=1)

    return pd.DataFrame(rows)

def seed_synthetic_sales():
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sales (
                id SERIAL PRIMARY KEY,
                product VARCHAR(100),
                category VARCHAR(50),
                revenue FLOAT,
                quantity INT,
                sale_date DATE
            )
        """))
        conn.commit()

        existing = conn.execute(text("SELECT COUNT(*) FROM sales")).scalar()
        if existing > 0:
            print(f"Sales table already has {existing} rows — skipping seed.")
            return

    df = generate_synthetic_sales()
    df.to_sql("sales", engine, if_exists="append", index=False, method="multi")
    print(f"Inserted {len(df)} synthetic sales records.")
    print("\nRevenue by category:")
    print(df.groupby("category")["revenue"].sum().sort_values(ascending=False).round(2))
    

if __name__ == "__main__":
    seed_synthetic_sales()