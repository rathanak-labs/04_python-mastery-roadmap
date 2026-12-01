# Requires: pip install pandas
import pandas as pd


sales = pd.DataFrame(
    [{"region": "east", "amount": 10}, {"region": "west", "amount": 7},
     {"region": "east", "amount": 5}]
)
summary = sales.groupby("region", as_index=False)["amount"].sum()
assert dict(zip(summary["region"], summary["amount"], strict=True)) == {"east": 15, "west": 7}
