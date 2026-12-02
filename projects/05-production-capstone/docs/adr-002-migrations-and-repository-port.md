# ADR-002: Repository Protocol and versioned SQL migrations

- **Status:** Accepted
- **Context:** Application rules should not be coupled to a particular database adapter, and schema evolution must be repeatable, reviewable, and safe to apply for this single-node service.
- **Decision:** Define the application's persistence dependency as a structural InventoryRepository Protocol. Keep SQLite as the composition-root-selected adapter. Store numbered SQL migrations with the adapter, record each version/name/SHA-256 checksum, and execute each migration plus its tracking insert in one SQLite transaction.
- **Consequences:** Use cases can be tested against fakes and a future PostgreSQL adapter can implement the same contract. Existing milestone-1 SQLite files can adopt migration 001 because its table creation is idempotent. Applied migration files are immutable; schema changes require a new numbered file. Startup migration is acceptable for this single-node exercise but production multi-instance deployments should use a dedicated migration job and deployment coordination.
- **Revisit when:** introducing a second database adapter, multi-instance deployment, zero-downtime schema changes, or a migration framework.
