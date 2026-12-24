from getpass import getpass

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.types import Date

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=getpass("MySQL password: "),
    host="localhost",
    database="supply_chain",
)
engine = create_engine(url)

files = {
    "suppliers": [],
    "products": [],
    "purchase_orders": ["order_date", "expected_date", "received_date"],
    "daily_stock": ["stock_date"],
}

for table, date_cols in files.items():
    df = pd.read_csv(f"data/raw/{table}.csv", parse_dates=date_cols)
    df.to_sql(table, engine, if_exists="replace", index=False,
              chunksize=5000, dtype={c: Date() for c in date_cols})
    print(table, len(df))