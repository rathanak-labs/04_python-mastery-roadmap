# Chapter 18 — Data Analysis

**Level:** Intermediate · **Prerequisites:** Chapters 01–17 · **Python:** 3.11+

## Learning outcomes
Use NumPy arrays and pandas DataFrames, distinguish vectorized operations from Python loops, inspect missing data, join and group data safely, and build reproducible analysis workflows.

## 1. Why data analysis needs specialized tools
Python lists are flexible but store references to general Python objects. Numeric analysis often benefits from homogeneous, compact arrays and operations implemented in optimized native code. NumPy provides n-dimensional arrays; pandas provides labeled tabular data structures and data-cleaning/grouping tools.

## 2. NumPy arrays
An ndarray has a shape, dtype, and data buffer. Unlike a list, a numeric ndarray generally stores homogeneous values in a compact representation.

~~~python
import numpy as np

prices = np.array([10.0, 20.0, 30.0])
with_tax = prices * 1.1
print(with_tax)  # [11. 22. 33.]
~~~

The multiplication is vectorized: the operation is implemented by NumPy's native routines rather than an explicit Python loop over each element. This can be faster, but creates output arrays and can consume substantial memory.

### Broadcasting
NumPy compares array shapes from the trailing dimensions. Dimensions are compatible when they are equal or one of them is 1. Broadcasting can apply a vector to rows/columns without manually copying it, but a large broadcasted result can still consume significant memory.

### Views and copies
Basic slicing often creates a view sharing the same data buffer; advanced indexing often creates a copy. Mutating a view can therefore mutate the original array. Understand this before modifying arrays in place.

## 3. pandas DataFrames
A DataFrame is a labeled two-dimensional table. A Series is a labeled one-dimensional array. Labels matter: many pandas operations align by index rather than purely by position.

~~~python
import pandas as pd

sales = pd.DataFrame([
    {"region": "east", "amount": 10},
    {"region": "west", "amount": 7},
    {"region": "east", "amount": 5},
])

summary = (
    sales.groupby("region", as_index=False)["amount"]
    .sum()
)
print(summary)
~~~

GroupBy follows split-apply-combine:
1. split rows by region;
2. aggregate amount within each group;
3. combine results into a new table.

Aggregation returns summary rows; transformation returns results aligned with original rows; filtration removes groups based on a condition. Choose the operation that matches the question.

## 4. Missing data
Missing values require a policy. Do not silently replace missing values with zero unless zero is semantically correct. Determine whether missing means unknown, not applicable, not collected, or a data pipeline failure.

Use isna/notna to inspect missing values. pandas has multiple missing-value representations depending on dtype; nullable pd.NA has three-valued logic and cannot be treated as an ordinary boolean. Use vectorized boolean operators (&, |, ~) with parentheses for Series conditions, not Python and/or.

## 5. Data validation before analysis
Before computing metrics:
- inspect column names and dtypes;
- verify units, currencies, and time zones;
- check duplicate keys;
- inspect missingness and outliers;
- validate join cardinality;
- confirm row counts before/after transformations;
- preserve source data and document cleaning rules.

A many-to-many join can multiply rows unexpectedly. Check whether keys are unique and use merge validation options where possible.

## 6. Reproducibility and data leakage
Separate raw data, cleaned data, analysis code, and outputs. Record data provenance, package versions, and assumptions. For predictive modeling, do not fit preprocessing using test data; that leaks information into evaluation. Fit transforms on training data and apply them to held-out data.

## 7. Common mistakes
- Confusing positional indexing with label indexing.
- Chained indexing and unclear view/copy behavior.
- Ignoring missing values.
- Joining on non-unique keys and silently multiplying rows.
- Summing values with inconsistent units/currencies.
- Treating a correlation as causal evidence.
- Applying Python loops where a clear vectorized operation exists.
- Using apply for operations that have a simpler built-in groupby/vectorized equivalent.

## 8. Performance and best practices
Read only needed columns and rows. Choose suitable dtypes, avoid unnecessary copies, and process large datasets in chunks when appropriate. Vectorization can reduce Python overhead, but giant intermediate arrays can increase memory pressure. Profile both time and peak memory. Use SQL for filtering/aggregation when the database is the right place to process the data.

## 9. When to use / when not to use
Use NumPy for numerical arrays and pandas for labeled tabular workflows. Use SQL for large data already stored in a relational database. For simple small data, standard-library csv/json may be enough. Do not introduce pandas into a tiny script that only needs to read a few rows.

## 10. Language comparison
- **C:** numeric loops can be efficient but require explicit data layout; NumPy uses native array kernels.
- **Java:** primitive arrays and dataframe libraries offer alternatives; Python's scientific ecosystem is highly integrated.
- **JavaScript:** typed arrays support numeric buffers but pandas-like tabular analysis is less central to core JS.
- **PHP:** data processing is possible, but Python's NumPy/pandas ecosystem is a major reason to choose Python for analysis.

## 11. Practice lab
1. Load a CSV and inspect shape, columns, and dtypes.
2. Find and classify missing values.
3. Group sales by region and month.
4. Join product and sales tables; validate key uniqueness.
5. Compare a Python loop with a vectorized NumPy calculation and measure memory.

**Challenge:** produce a reproducible sales analysis report with data-quality checks, documented cleaning decisions, group summaries, and tests for critical transformations. Explain every assumption.

## Interview check
- list versus ndarray?
- What is broadcasting?
- View versus copy?
- Explain split-apply-combine.
- Why can a join unexpectedly increase row count?
- What is data leakage?

## Further reading
- [NumPy user guide](https://numpy.org/doc/stable/user/)
- [NumPy broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html)
- [NumPy copies and views](https://numpy.org/doc/stable/user/basics.copies.html)
- [pandas GroupBy](https://pandas.pydata.org/docs/user_guide/groupby.html)
- [pandas missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)

## 13. Line-by-line worked lab: split-apply-combine in pandas

~~~python
import pandas as pd

sales = pd.DataFrame([
    {"region": "east", "amount": 10},
    {"region": "west", "amount": 7},
    {"region": "east", "amount": 5},
])
summary = sales.groupby("region", as_index=False)["amount"].sum()
print(summary)
~~~

1. Import pandas using its standard alias.
2. Construct a DataFrame from records; each dictionary is one row.
3. groupby("region") partitions rows by region.
4. ["amount"] selects the measure to aggregate.
5. sum adds each group's values.
6. as_index=False keeps region as an ordinary result column instead of making it the index.
7. print displays the resulting two-row summary.

Check row counts, missing data, and key uniqueness before grouping or joining. This example requires pandas, which is an optional third-party dependency.
## Study checkpoint

**Key takeaways**
- NumPy arrays provide typed numeric buffers and vectorized operations.
- pandas GroupBy follows split-apply-combine.
- Missingness, join cardinality, units, and data leakage must be handled explicitly.

**Flashcards**
- Q: What is broadcasting? A: Shape-compatible array operations without necessarily copying expanded data.
- Q: What is a view? A: An array view that can share an underlying data buffer.
- Q: What is GroupBy aggregation? A: Reducing each group to summary values.

**Mini quiz**
1. Why can a many-to-many join increase row count?
2. Why is pd.NA ambiguous in a boolean context?
3. What checks should happen before analysis?

## 14. Production-oriented worked lab: validate a dimension join

A correct-looking aggregate can still be wrong when a join duplicates fact rows. Validate the relationship before trusting totals.

~~~python
import pandas as pd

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

if products["product_id"].duplicated().any():
    raise ValueError("product_id must be unique")

enriched = orders.merge(
    products,
    on="product_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)
if not enriched["_merge"].eq("both").all():
    raise ValueError("some orders reference unknown products")

enriched = enriched.drop(columns="_merge")
enriched["revenue"] = enriched["quantity"] * enriched["unit_price"]
assert len(enriched) == len(orders)
print(enriched["revenue"].sum())  # 18.0
~~~

Execution walkthrough:
1. Each DataFrame represents a different grain: one row per order versus one row per product.
2. duplicated().any() checks that the dimension key is unique before joining.
3. merge(validate="many_to_one") asks pandas to enforce the expected relationship; it fails rather than silently accepting duplicate product keys.
4. indicator=True adds a temporary column identifying matched and unmatched rows.
5. The explicit match check prevents missing product references from being mistaken for zero-priced products.
6. Revenue is calculated only after the join has passed validation.
7. The row-count assertion is a useful invariant for this many-orders-to-one-product join.

In a real pipeline, log rejected records with their source identifiers and define whether the batch should fail or quarantine those records. Do not silently drop unmatched rows. This example requires pandas.

