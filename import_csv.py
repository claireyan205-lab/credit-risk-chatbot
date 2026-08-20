import pandas as pd
import sqlite3
import os

files = [
    "2025Q1.csv",
    "2025Q2.csv",
    "2025Q3.csv",
    "2025Q4.csv"
]

ROWS_PER_FILE = 50000
DB_PATH = "data.db"

dictionary = pd.read_excel(
    "crt-file-layout-and-glossary.xlsx"
)

dictionary = dictionary.sort_values("Field Position")

column_names = dictionary["Field Name"].tolist()

column_names = [
    name.strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("(", "")
        .replace(")", "")
    for name in column_names
]

print("Number of columns:", len(column_names))

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)

for file in files:
    print(f"Importing {file}...")

    df = pd.read_csv(
        file,
        sep="|",
        header=None,
        names=column_names,
        nrows=ROWS_PER_FILE,
        low_memory=False
    )

    df["source_file"] = os.path.basename(file)

    df.to_sql(
        "data",
        conn,
        if_exists="append",
        index=False
    )

    print(f"Imported {len(df):,} rows")

conn.close()

print("Finished!")