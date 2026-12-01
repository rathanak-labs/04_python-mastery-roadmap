# Chapter 25 — Production Best Practices

**Level:** Advanced · **Prerequisites:** Chapters 01–24 · **Python:** 3.11+

## Learning outcomes
Prepare a Python service for deployment, manage configuration and secrets safely, design logs/metrics/traces, harden input/process boundaries, automate CI/CD, plan backups and migrations, and respond to incidents.

## 1. What production-ready means
Production-ready does not mean “the program ran once.” It means the system can be configured, deployed, observed, secured, recovered, and changed while handling real users and failures.

A production service needs:
- repeatable builds and deployments;
- validated configuration;
- secret management;
- bounded resource usage and timeouts;
- structured logs, metrics, and traces;
- health/readiness checks;
- database migrations and backups;
- security controls and least privilege;
- rollback and incident procedures.

## 2. Configuration and secrets
Separate deploy-time configuration from source code. Validate required settings at startup:

~~~python
import os

def required_setting(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"required configuration missing: {name}")
    return value

database_url = required_setting("DATABASE_URL")
~~~

This fails early with a clear message. Do not print the value of a secret in logs or exception messages. For real deployments, use a managed secret store or platform-provided secret mechanism with least privilege, rotation, revocation, and audit. Environment variables are a delivery mechanism, not a complete secrets-management strategy.

Use secrets, not random, for security-sensitive tokens:

~~~python
import secrets

reset_token = secrets.token_urlsafe(32)
~~~

Passwords should not be stored in plaintext or reversibly encrypted. Use a dedicated password-hashing algorithm through a maintained authentication library.

## 3. Logging, metrics, and tracing
Logging records discrete events. Metrics measure aggregated behavior over time. Traces connect operations across service boundaries.

~~~python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def start_service():
    logger.info("service starting", extra={"component": "api"})
~~~

Use structured fields such as request_id, operation, outcome, and duration. Do not log passwords, access tokens, session cookies, private keys, or sensitive personal data. Avoid logging entire request bodies by default.

Metrics should include request count, error rate, latency distributions, queue depth, and resource saturation. Traces help identify where time is spent across services. Avoid high-cardinality metric labels such as user IDs.

## 4. Timeouts, retries, and resource bounds
Every external boundary should have a timeout: HTTP calls, database queries, subprocesses, queue operations, and lock acquisition where supported. Bound request sizes, upload sizes, worker concurrency, queue depth, and cache size.

Retries must be bounded and safe. Use exponential backoff with jitter for transient failures. Do not retry a non-idempotent operation without an idempotency strategy. A timeout does not prove the remote side did not complete the operation.

## 5. Security basics
- Validate and normalize untrusted input.
- Use parameterized SQL.
- Apply authorization at the server-side resource boundary.
- Keep dependencies patched and scan them.
- Use TLS and validate certificates.
- Store secrets outside source control and rotate exposed credentials.
- Use least privilege for database, cloud, and CI credentials.
- Avoid shell=True with untrusted input; prefer subprocess argument lists.
- Restrict file paths and uploaded content.
- Return generic public errors; keep diagnostic detail in protected logs.

Python's subprocess module does not implicitly invoke a shell when passed an argument sequence. Setting shell=True transfers quoting/injection responsibility to the application.

## 6. Packaging and reproducible environments
Use pyproject.toml for project metadata and build configuration. Pin or lock dependencies according to the project's deployment strategy. Build artifacts in CI and test the artifact that will actually be deployed. A virtual environment should be disposable and recreated from declared dependencies; do not commit .venv.

## 7. CI/CD and deployment
A practical pipeline:
1. install dependencies in a clean environment;
2. run formatting/linting and static checks;
3. run unit and integration tests;
4. build a wheel/container artifact;
5. scan dependencies and artifacts;
6. deploy to staging;
7. run smoke/health checks;
8. deploy progressively or with rollback capability.

Do not deploy directly from an unreviewed working tree. Use immutable artifacts and record the commit/build identity. Database migrations should be backward-compatible where rolling deployments require old and new application versions to overlap.

## 8. Database migrations, backups, and recovery
Migrations are versioned schema changes. Test them on realistic data volumes. Large table rewrites or locking operations may require staged migrations. Backups are only useful if restoration is tested. Define recovery point objective (RPO) and recovery time objective (RTO), encrypt backups, restrict access, and rehearse restore procedures.

## 9. Health checks and graceful shutdown
A liveness check asks whether the process is alive enough to continue. A readiness check asks whether it can serve traffic. During shutdown, stop accepting new work, finish or cancel in-flight work within a deadline, close connections, and flush logs. Do not report ready before required dependencies are initialized.

## 10. Common mistakes
- Hard-coded secrets or secrets committed to Git.
- Logging credentials or sensitive data.
- No timeout on external calls.
- Unbounded retries, queues, or caches.
- No tested backup restore.
- Unsafe schema migration during rolling deployment.
- No health/readiness checks.
- No rollback plan.
- Using shell=True with untrusted input.
- Treating passing unit tests as sufficient production validation.

## 11. Best practices and trade-offs
Automate repeatable checks. Keep production configuration external and validated. Use structured observability. Make dependencies and resource limits explicit. Rehearse deployment, rollback, and restore. Security and reliability are continuous processes; no checklist eliminates all risk.

Use containers when they improve environment consistency and deployment operations. Do not add Kubernetes or complex orchestration to a small service without a real operational need.

## 12. Language comparison
- **C:** deployment and memory/resource safety often require lower-level operational controls; Python services still depend on OS/container boundaries.
- **Java:** JVM tuning and managed runtimes add their own observability and deployment concerns.
- **JavaScript:** Node services share similar environment, dependency, observability, and async-boundary concerns.
- **PHP:** deployment commonly integrates web server/PHP-FPM configuration; secrets, logs, migrations, and backups remain universal concerns.

## 13. Practice lab
1. Move configuration out of source code and validate it at startup.
2. Add structured logs with request IDs and secret redaction.
3. Add timeouts and bounded retry behavior to an HTTP client.
4. Build CI checks for lint, type checking, tests, and package build.
5. Write a migration and test rollback/recovery strategy.
6. Create a backup and restore runbook; perform a test restore.

**Challenge:** deploy the inventory API to a staging environment. Include CI/CD, secrets management, health/readiness checks, structured observability, database migrations, backups, rollback instructions, and an incident response runbook. Demonstrate a failure scenario and recovery.

## Interview check
- What is the difference between liveness and readiness?
- Why is a timeout essential?
- Why must retries be idempotent or keyed?
- What belongs in logs versus metrics versus traces?
- Why test restore, not just backup?
- How do you safely roll out a database schema change?

## Further reading
- [Python logging](https://docs.python.org/3/library/logging.html)
- [secrets](https://docs.python.org/3/library/secrets.html)
- [subprocess security considerations](https://docs.python.org/3/library/subprocess.html#security-considerations)
- [venv](https://docs.python.org/3/library/venv.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [The Twelve-Factor App](https://12factor.net/)

## 13. Line-by-line worked lab: validate configuration and log safely

~~~python
import logging
import os

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

def required_setting(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"missing configuration: {name}")
    return value

logger.info("service starting")
database_url = required_setting("DATABASE_URL")
~~~

1. Import logging and environment access.
2. Configure the log threshold from an environment variable with a safe default.
3. Create a module-scoped logger.
4. Define a function to read a required setting.
5. os.getenv returns a string or None.
6. Fail during startup if the setting is absent/empty; fail-fast prevents serving requests with invalid configuration.
7. Log a non-sensitive startup event.
8. Read the database URL, but never print or log its secret-bearing contents.

Production systems should use a secret manager or platform secret injection, least privilege, rotation, and audit. This minimal example demonstrates validation, not complete secrets management.
## Study checkpoint

**Key takeaways**
- Production readiness includes deployment, observability, security, recovery, and operability.
- Secrets must be protected, least-privileged, rotated, revocable, and never logged.
- Timeouts, bounded resources, tested backups, and rollback plans are core reliability practices.

**Flashcards**
- Q: Liveness versus readiness? A: Process alive versus able to serve traffic.
- Q: Why test backup restoration? A: A backup is useful only if recovery actually works.
- Q: Why use secrets.token_urlsafe? A: It generates cryptographically strong random tokens.

**Mini quiz**
1. Why doesn't an environment variable alone solve secrets management?
2. What is the difference between logs, metrics, and traces?
3. Why must retries be bounded and safe for the operation?
