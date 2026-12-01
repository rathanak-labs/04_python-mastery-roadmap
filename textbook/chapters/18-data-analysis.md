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

## 12. Line-by-line worked lab: split-apply-combine in pandas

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

## 13. Production-oriented worked lab: validate a dimension join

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



## 14. The NumPy array model: shape, dtype, strides, and buffer

An ndarray is not simply a Python list with faster syntax. It is an object describing a multidimensional view over a data buffer. Important metadata includes:

- **dtype:** how each element is represented and interpreted (for example, 64-bit floating point or 32-bit integer).
- **shape:** the number of elements along each axis.
- **strides:** the byte step used to move along each axis.
- **data buffer:** the underlying memory containing element bytes.

For a C-contiguous two-dimensional array with shape `(rows, columns)`, moving one column typically advances by one element's byte width; moving one row advances by `columns * itemsize` bytes. This is a common layout, not a requirement for every ndarray. Transposes and slices can have different strides without moving the data.

```text
ndarray object
  ├── dtype: float64
  ├── shape: (2, 3)
  ├── strides: (24, 8) bytes   # example C-contiguous layout
  └── data buffer
       [ 1.0 ][ 2.0 ][ 3.0 ][ 4.0 ][ 5.0 ][ 6.0 ]
```

A Python list stores references to Python objects; a numeric NumPy array stores values in a typed buffer. This reduces per-element object overhead and allows native loops to process contiguous memory efficiently. Object-dtype arrays are an important exception: they store references to Python objects and do not have the same numeric representation/performance characteristics.

Inspect `array.dtype`, `array.shape`, `array.ndim`, `array.itemsize`, `array.nbytes`, and `array.strides` instead of guessing the layout.

## 15. Indexing, views, copies, and mutation

Basic slicing usually creates a view for ndarray data. The view has its own array metadata but shares the underlying buffer. Advanced indexing (for example, an integer index array or boolean mask) returns a copy in standard NumPy indexing semantics.

```python
import numpy as np

original = np.arange(6)
view = original[1:4]
view[0] = 99
assert original[1] == 99

selected = original[[1, 3]]
selected[0] = -1
assert original[1] == 99
```

The first mutation is visible through `original` because `view` aliases the same data. The second is not because advanced indexing created independent storage. Use `np.shares_memory(a, b)` when aliasing matters. Use `copy()` to request independent storage; avoid copying large arrays without a reason.

This is an ownership problem as much as a speed problem: a function that mutates a view can unexpectedly mutate its caller's data. Document whether a function mutates input, returns a view, or returns an independent result.

## 16. Broadcasting and vectorization: what happens and what does not

Broadcasting compares shapes from the rightmost axis toward the left. Two dimensions are compatible when they are equal or at least one is 1. Missing leading dimensions are treated as 1. The conceptual expansion does not usually allocate a repeated copy of the smaller input, but the result of an operation is still materialized unless the operation is designed otherwise.

Example: an array shaped `(3, 1)` plus an array shaped `(1, 4)` produces a result shaped `(3, 4)`.

```text
A (3 × 1)          B (1 × 4)          result (3 × 4)
[ 1 ]              [ 10 20 30 40 ]    [ 11 21 31 41 ]
[ 2 ]       +                          [ 12 22 32 42 ]
[ 3 ]                                  [ 13 23 33 43 ]
```

Vectorization moves iteration out of Python-level loops into array operations, often using optimized native kernels. It does not mean every expression is free: intermediate arrays consume memory, dtype conversions cost time, and some operations are memory-bandwidth bound. For large expressions, measure peak memory and consider in-place operations or chunking where safe.

## 17. Dtypes, numeric correctness, and missing values

Dtypes affect memory use, representable range, precision, and operation semantics. Integer overflow can occur in fixed-width integer dtypes; floating-point values approximate many real numbers and are subject to rounding. Do not use binary floating point for exact decimal money calculations without a deliberate representation strategy. Integer minor units (such as cents) or Python's Decimal may be more appropriate depending on the problem.

Mixed input values can cause NumPy to choose a wider or less specific dtype. Inspect the result rather than assuming it. Convert deliberately with `astype`, understanding that conversion can allocate a new array and can lose information.

Missing data is not one universal representation:
- NumPy floating arrays often use `np.nan`.
- pandas uses dtype-dependent sentinels, including `pd.NA`, `NaT`, and `np.nan`.
- Nullable pandas dtypes can preserve integer/boolean semantics while representing missingness.

Use `isna()` / `notna()` to test missingness. Do not compare missing values with equality as a general missingness test. `pd.NA` uses three-valued logic: an expression can remain unknown, and converting that unknown directly to bool raises an error. Decide whether to drop, impute, retain, or flag missing values based on the meaning of the field and the analysis question.

## 18. pandas indexing and label alignment

A Series has both values and an index. A DataFrame has row and column labels. Label-aware operations are powerful, but they differ from purely positional operations.

- `loc` selects by label.
- `iloc` selects by integer position.
- `at` and `iat` are scalar accessors.
- Boolean Series are aligned by index labels in relevant operations.

Avoid chained indexing such as `frame[mask]["amount"] = value`. It makes mutation semantics unclear and can produce warnings or fail to update the intended object. Prefer one explicit assignment, for example `frame.loc[mask, "amount"] = value`. When you want a separate working table, call `copy()` and make that ownership decision visible.

## 19. GroupBy: aggregation, transformation, and filtration

GroupBy is split-apply-combine:
1. split rows into groups according to one or more keys;
2. apply an operation to each group;
3. combine the group results.

The three common operation families answer different questions:
- **Aggregation:** one or more summary rows per group (sum, mean, count, min/max).
- **Transformation:** values aligned back to the original rows (for example, each row's deviation from its group mean).
- **Filtration:** keep or remove whole groups according to a group-level condition.

Prefer built-in reductions over a Python callback when the operation is already supported. Built-ins can use optimized implementations and communicate intent more clearly. Specify whether null group keys should be included, and be aware that categorical group behavior and defaults can vary with pandas versions; set options explicitly when reproducibility matters.

## 20. Merge, join, and concat: cardinality is a correctness property

A merge is a relational operation. Before joining, identify the grain of each table and the intended relationship:
- one-to-one;
- one-to-many;
- many-to-one;
- many-to-many.

A duplicate key on both sides can multiply matching rows. This changes sums and counts even though the resulting table looks plausible. Use `validate="one_to_one"`, `validate="many_to_one"`, or the appropriate supported relationship to enforce expectations. Use `indicator=True` to inspect matched and unmatched records. Assert expected row counts and uniqueness invariants where applicable.

A left join preserves left-side rows but may create missing values for unmatched right-side columns. An inner join discards unmatched rows. Neither is automatically correct; choose according to the business meaning and report the number of unmatched records.

Use `concat` to stack or align objects along an axis; it is not a replacement for a relational merge. Check index behavior and duplicates when concatenating.

## 21. Time series, dates, and time zones

Time-series analysis requires a clear definition of time:
- Is the source timestamp UTC or local wall time?
- Does the value include a timezone offset?
- What calendar defines a month, week, or business day?
- How should daylight-saving transitions be treated?

Parse timestamps explicitly and localize/convert time zones intentionally. A naive datetime does not identify an unambiguous instant. Convert to UTC for storage/interchange when appropriate, then convert to the reporting timezone for calendar grouping. Resampling requires a datetime-like index or an explicit datetime column; define the interval, label/closed side, and missing-period policy.

Do not interpret a timestamp string as UTC merely because it looks ISO-like. Preserve source timezone metadata and document assumptions.

## 22. Data ingestion, schema drift, and chunking

A reliable ingestion pipeline validates the input boundary:
1. record source, retrieval time, and file checksum/identifier where practical;
2. define expected columns and dtypes;
3. parse dates and numeric values explicitly;
4. reject or quarantine malformed records with reasons;
5. check duplicate keys and required fields;
6. compare input/output row counts;
7. record cleaning decisions and package versions.

CSV has weak type information. Values such as empty strings, "NA", identifiers with leading zeros, and locale-formatted numbers need explicit parsing rules. Avoid letting a parser infer an identifier as a number if leading zeros are meaningful.

For datasets larger than memory, read selected columns and process in chunks. Chunk processing is straightforward for row-wise filters and mergeable aggregations (count, sum, min/max); exact medians, global deduplication, and joins may require state or external storage. Chunking is not automatically a solution if a single group or intermediate result still grows without bound.

## 23. Reproducibility, testing, and leakage

A reproducible analysis records:
- input data provenance and version;
- Python and library versions;
- transformations and validation rules;
- timezone, unit, currency, and missing-value policies;
- random seeds where randomness is used;
- output schema and report generation steps.

Test transformations with small hand-computable fixtures, boundary cases, missing values, duplicate keys, and empty inputs. Assert schema and invariants, not just a final total. For predictive workflows, split data before fitting learned preprocessing. Fit imputation, scaling, feature selection, and encoding only on training data; apply the learned transforms to validation/test data. Otherwise information from held-out data leaks into training and makes evaluation optimistic.

A notebook is useful for exploration, but move stable logic into importable functions and test it. Keep execution order deterministic and avoid hidden state in notebook globals.

## 24. Memory and execution trace for a vectorized calculation

Consider `net = (prices * quantities) * (1 - discount)`:
1. Python resolves the names and calls NumPy's array operations.
2. NumPy checks shapes and dtypes for the first multiplication.
3. It allocates a result buffer for element-wise products in the ordinary non-in-place expression.
4. The second operation broadcasts the scalar discount and computes another result.
5. The name `net` is bound to the final ndarray object.
6. Temporary arrays become eligible for release when no references remain; exact allocator reuse is an implementation detail.

For large arrays, two full-size temporaries can dominate memory. A carefully chosen `out=` operation may reuse a buffer, but in-place mutation changes ownership expectations and may be unsafe if the original input is needed later.

## 25. Performance and complexity

For arrays with (n) elements, a simple element-wise operation is typically (O(n)) time and allocates (O(n)) output storage when producing a new array. Broadcasting can avoid copying the broadcasted input but does not avoid the size of the output. A sort is typically (O(n \log n)) for common sorting algorithms, with details depending on the operation and implementation.

A DataFrame groupby or merge cost depends on key cardinality, sorting/hash strategy, data layout, and memory. Do not promise a single Big-O bound for every pandas operation. Measure realistic data and inspect memory use. Reduce columns early, choose appropriate dtypes, avoid repeated concatenation in loops, and prefer one final concat over repeatedly growing a DataFrame.

## 26. Language and tool comparisons

- **C:** explicit contiguous buffers and loops provide control; NumPy exposes typed buffers and native kernels with Python-level ergonomics.
- **Java:** primitive arrays and libraries such as dataframe/columnar tools can process data; pandas offers index/label semantics and an interactive scientific ecosystem.
- **JavaScript:** typed arrays are useful for numeric buffers; general tabular grouping/joining typically requires libraries or database operations.
- **PHP:** arrays are flexible general-purpose structures; NumPy/pandas provide a specialized numeric and tabular stack in Python.

Use NumPy when numerical array semantics matter, pandas when labeled tabular transformations are valuable, and SQL when the database can efficiently perform filtering, joins, and aggregation close to stored data. Avoid forcing all data into pandas if it exceeds memory or a distributed/columnar engine is more appropriate.

## 27. Practice progression

1. **Beginner:** create arrays, inspect shape/dtype, and calculate a vectorized total.
2. **Easy:** select rows/columns with loc and iloc; handle missing values with an explicit policy.
3. **Intermediate:** group sales by region/month and explain aggregation versus transformation.
4. **Advanced:** validate a many-to-one join, detect unmatched keys, and preserve row-count invariants.
5. **Interview:** explain views/copies, broadcasting, nullable values, join cardinality, and leakage.
6. **Real-world project:** build a reproducible data pipeline that ingests CSV files, validates schema, quarantines bad records, joins dimensions, computes time-series summaries, tests invariants, and emits a versioned report.

## 28. Flashcards, mini quiz, and challenge

**Flashcards**
- Q: What is an ndarray stride? A: The byte offset used to move along an axis.
- Q: Why can a view mutate its parent? A: Both arrays can reference the same underlying data buffer.
- Q: Does broadcasting necessarily copy the smaller input? A: Usually not; the operation can use compatible shape/stride metadata.
- Q: What is join cardinality? A: The expected relationship between key occurrences on both sides of a join.
- Q: Why validate a merge? A: To prevent duplicated/missing keys from silently changing the analysis.
- Q: What is data leakage? A: Using information from held-out evaluation data during model fitting or preprocessing.

**Mini quiz**
1. An array slice is modified and the original changes. What memory relationship explains this?
2. Why can `a[:, None] + b[None, :]` create a large allocation even though broadcasting avoids copying inputs?
3. When should you use GroupBy transform rather than aggregate?
4. What does `validate="many_to_one"` protect against?
5. Why should imputation be fitted only on training data?

**Challenge**
Build an auditable sales-analysis pipeline from two CSV files. Define table grain and key constraints; validate schema, units, missingness, duplicate keys, and join cardinality; parse timezone-aware dates; calculate monthly and regional summaries; quarantine invalid rows with reasons; test row-count and total invariants; and write a short report describing assumptions, limitations, package versions, and memory/performance trade-offs.

## Official documentation

- [NumPy ndarray](https://numpy.org/doc/stable/reference/arrays.ndarray.html)
- [NumPy indexing](https://numpy.org/doc/stable/user/basics.indexing.html)
- [NumPy data types](https://numpy.org/doc/stable/user/basics.types.html)
- [NumPy ufuncs](https://numpy.org/doc/stable/user/basics.ufuncs.html)
- [pandas indexing](https://pandas.pydata.org/docs/user_guide/indexing.html)
- [pandas merge and join](https://pandas.pydata.org/docs/user_guide/merging.html)
- [pandas time series](https://pandas.pydata.org/docs/user_guide/timeseries.html)
- [pandas IO tools](https://pandas.pydata.org/docs/user_guide/io.html)
- [pandas scaling to large datasets](https://pandas.pydata.org/docs/user_guide/scale.html)
