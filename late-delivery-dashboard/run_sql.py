"""Loads the 4 Olist CSV files, runs the SQL, and saves orders_clean.csv."""
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
DATA = HERE / "data"

db = sqlite3.connect(HERE / "olist.db")

# 1. Load each CSV file into a database table
for table in ["orders", "customers", "order_items", "order_reviews"]:
    df = pd.read_csv(DATA / f"olist_{table}_dataset.csv")
    df.to_sql(table, db, if_exists="replace", index=False)
    print(f"Loaded {table}: {len(df):,} rows")

# 2. Create the clean table
db.executescript((HERE / "sql" / "01_clean_data.sql").read_text(encoding="utf-8"))

# 3. Save it for Power BI
clean = pd.read_sql("SELECT * FROM orders_clean", db)
clean.to_csv(DATA / "orders_clean.csv", index=False)
print(f"\nSaved data/orders_clean.csv: {len(clean):,} rows")

# 4. Print the answer to each analysis question
for query in (HERE / "sql" / "02_analysis.sql").read_text(encoding="utf-8").split(";"):
    if query.strip():
        print("\n" + query.strip().splitlines()[0])
        print(pd.read_sql(query, db).to_string(index=False))

db.close()
