import sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent
DATA = BASE / "data"
DB = DATA / "fish.db"

print("Data folder:", DATA)
print("CSV files found:", [p.name for p in DATA.glob("*.csv")])

conn = sqlite3.connect(DB)

def load(csv_name, table, chunksize=50_000):
    path = DATA / csv_name
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}")
    total = 0
    first = True
    for chunk in pd.read_csv(path, index_col=0, chunksize=chunksize):
        chunk.to_sql(table, conn, if_exists="replace" if first else "append", index=False)
        first = False
        total += len(chunk)
    print(f"{table}: {total} rows loaded from {csv_name}")

load("FW_Fish_Sites_2026-09-20.csv", "sites")
load("FW_Fish_Counts_2026-09-20.csv", "surveys")
load("FW_Fish_Individual_Lengths_2026-09-20.csv", "fish")

conn.execute("CREATE INDEX IF NOT EXISTS idx_surveys_site ON surveys(SITE_ID)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_fish_site ON fish(SITE_ID)")
conn.commit()
conn.close()
print("Done:", DB)