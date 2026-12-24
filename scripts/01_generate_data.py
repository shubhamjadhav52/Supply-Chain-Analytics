import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dates = pd.date_range("2024-01-01", "2025-12-31")

suppliers = pd.DataFrame({
    "supplier_id": range(1, 21),
    "supplier_name": [f"Supplier {i}" for i in range(1, 21)],
    "city": rng.choice(["Mumbai", "Pune", "Ahmedabad", "Delhi", "Chennai"], 20),
})
# chance of a late delivery for each supplier
late_rate = rng.uniform(0.05, 0.4, 20)

products, orders, stock = [], [], []

for pid in range(1, 201):
    category = rng.choice(["Electrical", "Hardware", "Packaging", "Tools", "Safety"])
    sid = int(rng.integers(1, 21))
    cost = int(rng.integers(50, 2000))
    slow = rng.random() < 0.15
    demand_avg = rng.uniform(0.2, 1) if slow else rng.uniform(5, 30)
    lead = int(rng.integers(5, 15))
    products.append([pid, f"Product {pid}", category, sid, cost, round(cost * 1.3)])

    qty = int(demand_avg * 30) + 5
    reorder_at = int(demand_avg * (lead + 3))
    on_hand = qty * (8 if slow else 1)
    pending = None

    for day in dates:
        if pending and day >= pending[0]:
            on_hand += pending[1]
            pending = None

        demand = rng.poisson(demand_avg)
        sold = min(demand, on_hand)
        on_hand -= sold
        stock.append([day.date(), pid, demand, sold, on_hand])

        if pending is None and on_hand <= reorder_at:
            expected = day + pd.Timedelta(days=lead)
            late = rng.random() < late_rate[sid - 1]
            received = expected + pd.Timedelta(days=int(rng.integers(2, 10)) if late else 0)
            pending = (received, qty)
            orders.append([len(orders) + 1, pid, sid, day.date(), expected.date(),
                           received.date() if received <= dates[-1] else None, qty])

products = pd.DataFrame(products, columns=["product_id", "product_name", "category",
                                           "supplier_id", "unit_cost", "unit_price"])
orders = pd.DataFrame(orders, columns=["order_id", "product_id", "supplier_id", "order_date",
                                       "expected_date", "received_date", "quantity"])
stock = pd.DataFrame(stock, columns=["stock_date", "product_id", "demand", "units_sold",
                                     "closing_stock"])

# messy data to clean later
products.loc[products.sample(8, random_state=1).index, "category"] = None
stock = pd.concat([stock, stock.sample(300, random_state=2)])

suppliers.to_csv("data/raw/suppliers.csv", index=False)
products.to_csv("data/raw/products.csv", index=False)
orders.to_csv("data/raw/purchase_orders.csv", index=False)
stock.to_csv("data/raw/daily_stock.csv", index=False)

print("suppliers:", len(suppliers))
print("products:", len(products))
print("purchase orders:", len(orders))
print("daily stock rows:", len(stock))