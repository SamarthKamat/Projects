"""Creates olist.db with 2 tables: orders and states."""
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent

db = sqlite3.connect(HERE / "olist.db")
for table, file in {"orders": "orders_clean.csv", "states": "states.csv"}.items():
    df = pd.read_csv(HERE / "data" / file)
    df.to_sql(table, db, if_exists="replace", index=False)
    print(f"{table}: {len(df):,} rows")
db.close()
