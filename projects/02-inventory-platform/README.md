# Project 02 — Inventory Platform

Build an inventory domain that imports CSV data, validates stock changes, and persists records in SQLite then PostgreSQL.

Requirements: product and stock movement models; row-level CSV errors; repository boundary; parameterized SQL; constraints; migrations; transactions; tests for insufficient stock, duplicate SKUs, rollback, concurrent updates; import benchmark.

Stretch: audit history, pagination, role-based access, async notifications, query-plan analysis.

Done when database constraints protect invariants and failures cannot leave partial updates.
