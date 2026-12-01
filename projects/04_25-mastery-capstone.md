# 04_25 — Python Mastery Capstone

**Level:** L7. Independently deliver and defend a complete Python system.

## Choose a problem
Select a real, bounded problem. Write user stories, acceptance criteria, non-functional requirements, and explicit out-of-scope items.

## Required engineering evidence
- Domain model and architecture diagram.
- At least one architecture decision record.
- Typed interfaces where useful and runtime validation at boundaries.
- Automated tests for rules, integration, security-sensitive behavior, and failures.
- Reproducible setup, migrations, and configuration docs.
- CI for tests, lint, and type checks.
- Security review and secret-handling strategy.
- Logs, useful metrics, health checks, operational runbook.
- Performance experiment with representative workload.
- Rollback/recovery plan and known limitations.
- One deep Python investigation: bytecode, memory/reference behavior, concurrency, or profiling.

## Review questions
- What requirement drove the architecture?
- Which components should remain together?
- What happens when a dependency fails?
- How do you prevent duplicate side effects?
- Which invariants are database-enforced?
- What did you measure before optimizing?
- Which behaviors are Python guarantees vs CPython/version details?
- What changes at 10x load, and what evidence supports the change?

## Definition of done
A reviewer can clone, configure, run, test, understand, and operate the project. You can explain design, failure modes, limitations, and trade-offs without reading from the README.
