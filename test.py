import pandas as pd

dictionary = pd.read_excel(
    "crt-file-layout-and-glossary.xlsx"
).sort_values("Field Position")

with open("2025Q1.csv", "r", encoding="utf-8") as f:
    values = f.readline().rstrip("\n").split("|")

for i in range(20):
    print(
        i + 1,
        "|",
        dictionary.iloc[i]["Field Name"],
        "|",
        repr(values[i])
    )