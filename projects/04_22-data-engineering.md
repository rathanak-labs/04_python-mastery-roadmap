# 04_22 — Data Engineering Pipeline

**Level:** L5. **Stack:** Python, pandas/NumPy where useful, file/database storage, pytest.

## Goal
Ingest imperfect data, validate assumptions, transform it, and produce trustworthy outputs.

## Pipeline stages
1. Ingest raw files/API data without silently altering source.
2. Validate schema, required fields, types, and domain constraints.
3. Normalize and transform in explicit steps.
4. Deduplicate using documented keys and rules.
5. Persist output atomically or with recoverable checkpoints.
6. Report rejected rows, counts, and data-quality metrics.

## Requirements
- Deterministic run for same input and configuration.
- Clear raw/intermediate/curated separation.
- Tests for malformed rows, missing values, duplicates, and empty input.
- Logging and run metadata; no sensitive values in logs.
- Data dictionary and transformation rationale.

## Acceptance criteria
- [ ] Clean environment reproduces the pipeline.
- [ ] Invalid data is quarantined/reported, not silently lost.
- [ ] Tests cover schema/transformation edge cases.
- [ ] Memory use is considered for larger datasets.
- [ ] Output lineage and assumptions are documented.

## Stretch
Add incremental processing, scheduling, quality dashboards, and partitioned outputs.
