"""Runnable NumPy and pandas examples for Chapter 18.

Install the optional dependencies with: pip install numpy pandas
"""
import numpy as np
import pandas as pd


def summarize_sales(sales: pd.DataFrame) -> pd.DataFrame:
    """Return total amount by region, retaining a normal region column."""
    required = {"region", "amount"}
    missing = required.difference(sales.columns)
    if missing:
        raise ValueError(f"missing required columns: {sorted(missing)}")
    return sales.groupby("region", as_index=False, dropna=False)["amount"].sum()


def enrich_orders(orders: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Perform a checked many-to-one dimension join and calculate revenue."""
    if products["product_id"].duplicated().any():
        raise ValueError("product_id must be unique in products")

    enriched = orders.merge(
        products,
        on="product_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )
    if not enriched["_merge"].eq("both").all():
        raise ValueError("orders contain unknown product identifiers")

    enriched = enriched.drop(columns="_merge")
    enriched["revenue"] = enriched["quantity"] * enriched["unit_price"]
    if len(enriched) != len(orders):
        raise AssertionError("many-to-one join unexpectedly changed order row count")
    return enriched


def missing_value_report(frame: pd.DataFrame) -> pd.Series:
    """Count missing values per column without conflating them with zero."""
    return frame.isna().sum()


def demonstrate_numpy_memory() -> tuple[bool, bool]:
    """Show that basic slicing can share memory while advanced indexing copies."""
    original = np.arange(6)
    view = original[1:4]
    selected = original[[1, 3]]

    shares_view = bool(np.shares_memory(original, view))
    shares_selected = bool(np.shares_memory(original, selected))

    view[0] = 99
    assert original[1] == 99
    selected[0] = -1
    assert original[1] == 99
    return shares_view, shares_selected


def demonstrate_broadcasting() -> np.ndarray:
    """Add a column vector to a row vector to produce a 3-by-4 result."""
    rows = np.array([[1], [2], [3]])
    columns = np.array([[10, 20, 30, 40]])
    return rows + columns


def main() -> None:
    sales = pd.DataFrame(
        [
            {"region": "east", "amount": 10},
            {"region": "west", "amount": 7},
            {"region": "east", "amount": 5},
        ]
    )
    summary = summarize_sales(sales)
    assert dict(zip(summary["region"], summary["amount"], strict=True)) == {
        "east": 15,
        "west": 7,
    }

    orders = pd.DataFrame(
        [
            {"order_id": 1, "product_id": "A", "quantity": 2},
            {"order_id": 2, "product_id": "B", "quantity": 1},
        ]
    )
    products = pd.DataFrame(
        [
            {"product_id": "A", "unit_price": 5.0},
            {"product_id": "B", "unit_price": 8.0},
        ]
    )
    enriched = enrich_orders(orders, products)
    assert enriched["revenue"].tolist() == [10.0, 8.0]
    assert len(enriched) == len(orders)

    with_missing = pd.DataFrame(
        [{"name": "Ada", "score": 10}, {"name": "Grace", "score": None}]
    )
    assert missing_value_report(with_missing).to_dict() == {"name": 0, "score": 1}

    assert demonstrate_numpy_memory() == (True, False)
    assert demonstrate_broadcasting().tolist() == [
        [11, 21, 31, 41],
        [12, 22, 32, 42],
        [13, 23, 33, 43],
    ]

    # Nullable values are not ordinary booleans: inspect missingness explicitly.
    nullable = pd.Series([1, pd.NA], dtype="Int64")
    assert nullable.isna().tolist() == [False, True]

    print("data analysis examples passed")


if __name__ == "__main__":
    main()
