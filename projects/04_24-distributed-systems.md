# 04_24 — Distributed Systems Lab

**Level:** L6. Explore failure across service and message boundaries.

## Topics
- At-least-once delivery, duplicates, idempotent consumers.
- Outbox/inbox, retries, dead-letter handling.
- Ordering, versioning, consistency, eventual convergence.
- Caching, invalidation, stale data, stampede risks.
- Timeouts, circuit breakers, observability, recovery objectives.

## Experiments
Inject duplicate/delayed messages; crash a worker after a side effect but before acknowledgement; replay events; take dependencies offline; inspect outbox recovery.

## Acceptance criteria
- [ ] Each message has a stable identity.
- [ ] Consumer side effects are idempotent or deduplicated.
- [ ] Retry/dead-letter policy is documented.
- [ ] Partial failure and recovery are demonstrated.
- [ ] Architecture is no more distributed than requirements justify.
