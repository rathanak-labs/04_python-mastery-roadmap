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

## 14. Line-by-line worked lab: validate configuration and log safely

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

## 15. Validate configuration as typed application input

Environment variables are strings. Parse and validate them once at startup instead of scattering os.getenv calls throughout business logic.

~~~python
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    environment: str
    database_url: str
    request_timeout_seconds: float


def load_settings(environ: dict[str, str] | None = None) -> Settings:
    source = os.environ if environ is None else environ

    environment = source.get("APP_ENV", "development").strip().lower()
    database_url = source.get("DATABASE_URL", "").strip()
    raw_timeout = source.get("REQUEST_TIMEOUT_SECONDS", "3.0")

    if environment not in {"development", "test", "staging", "production"}:
        raise ValueError("APP_ENV is not a supported environment")
    if not database_url:
        raise ValueError("DATABASE_URL is required")

    try:
        timeout = float(raw_timeout)
    except ValueError as error:
        raise ValueError("REQUEST_TIMEOUT_SECONDS must be numeric") from error

    if not 0 < timeout <= 60:
        raise ValueError("REQUEST_TIMEOUT_SECONDS must be between 0 and 60")

    return Settings(environment, database_url, timeout)


settings = load_settings()
~~~

Why this design works:
1. Settings is an immutable configuration object; the rest of the application receives one validated object.
2. environ injection makes the loader testable without mutating the real process environment.
3. Parsing converts a string into the numeric type expected by the HTTP client.
4. Invalid or unsafe values fail before the service begins accepting traffic.
5. The configuration object contains a database URL, which may include credentials; never print the object or log secret-bearing fields.

A production system should use a secret manager or a platform's secret injection facility for credentials, with scoped access, audit, rotation, and revocation. Configuration validation does not itself protect secrets.

## 16. Structured logs and request context

Logs should answer: what happened, where, when, and with what outcome? Keep sensitive values out of the log event. Add request context explicitly rather than relying on a global mutable variable.

~~~python
import logging


logger = logging.getLogger("inventory")


def handle_request(request_id: str, sku: str) -> None:
    adapter = logging.LoggerAdapter(
        logger,
        {
            "request_id": request_id,
            "operation": "lookup_inventory",
            "sku": sku,
        },
    )
    adapter.info("request accepted")
~~~

LoggerAdapter attaches contextual fields to log records. The default formatter may not display arbitrary fields; configure a formatter or structured logging handler that serializes the approved fields. Treat sku as potentially sensitive in some domains and apply the application's data classification policy. Never log credentials, bearer tokens, session cookies, private keys, or full request bodies by default.

### Logs, metrics, and traces

- **Logs** explain individual events and failures.
- **Metrics** aggregate behavior over time, such as request rate, error ratio, latency percentiles, queue depth, and resource saturation.
- **Traces** connect spans across services to show where a request spent time.

Avoid high-cardinality metric labels such as user IDs, request IDs, or raw URLs. Put unique identifiers in logs/traces, not as unbounded metric dimensions.

## 17. Safe boundaries: subprocesses, files, and network calls

Prefer argument sequences with subprocess APIs:

~~~python
import subprocess

completed = subprocess.run(
    ["python", "-m", "compileall", "src"],
    check=True,
    capture_output=True,
    text=True,
    timeout=30,
)
print(completed.returncode)
~~~

The argument list avoids shell parsing. check=True raises when the command exits nonzero; timeout bounds execution. Do not pass untrusted strings as command arguments unless the target program's argument semantics are also safe. Avoid shell=True for untrusted input.

For file access, resolve paths under an allowed root and reject paths that escape it. For uploads, enforce size limits, validate actual content rather than trusting a filename or Content-Type header, store outside executable web roots, and scan where the threat model requires it.

For HTTP clients, set connect/read or total timeouts as supported, validate TLS certificates, cap response sizes, restrict destinations when user input influences URLs, and define retry rules. A timeout means the caller stopped waiting; the remote operation may still have completed.

## 18. Dependency and build supply-chain hygiene

- Declare direct dependencies and supported Python versions in pyproject.toml.
- Use a lock file or constraints appropriate to the deployment process.
- Review and update dependencies regularly; prioritize security advisories.
- Build artifacts in a clean CI environment.
- Test the wheel/container artifact that will actually be deployed.
- Pin CI actions and base images according to the organization's supply-chain policy.
- Generate and retain an inventory of dependencies (SBOM) when required.
- Do not install unreviewed packages dynamically in production startup code.

A lock file improves repeatability but does not prove a dependency is safe. Review provenance, maintainers, license, known vulnerabilities, and whether the package is actually needed.

## 19. Database change and deployment compatibility

A rolling deployment may run old and new application versions at the same time. A safe schema change often follows an expand-and-contract sequence:

1. **Expand:** add a nullable column/table or other backward-compatible structure.
2. Deploy code that can read the old and new representation and begins writing the new one.
3. Backfill existing rows in bounded batches with progress and retry safety.
4. Verify consistency and switch reads to the new representation.
5. **Contract:** remove the old structure only after no deployed code depends on it.

Do not combine a destructive migration and application rollout unless the deployment guarantees compatibility. Test migration duration, locking behavior, rollback/forward-repair strategy, and recovery against realistic data volumes.

## 20. Health, readiness, and graceful shutdown

A liveness endpoint should answer whether the process is alive enough for the orchestrator to keep it running. It should not fail merely because a downstream service is temporarily unavailable, or it can create restart cascades.

A readiness endpoint should answer whether the instance can safely receive new traffic. It may depend on startup completion and critical dependencies. Keep health endpoints cheap and avoid exposing secrets or internal diagnostics publicly.

A graceful shutdown sequence is:
1. mark the instance not ready;
2. stop accepting new requests or jobs;
3. finish in-flight work within a configured deadline;
4. cancel or requeue work that cannot finish safely;
5. close database, network, and queue connections;
6. flush logs/telemetry and exit.

## 21. Practical lab: test configuration without touching the host environment

~~~python
def test_settings_loader():
    settings = load_settings(
        {
            "APP_ENV": "test",
            "DATABASE_URL": "sqlite:///test.db",
            "REQUEST_TIMEOUT_SECONDS": "2.5",
        }
    )

    assert settings.environment == "test"
    assert settings.database_url == "sqlite:///test.db"
    assert settings.request_timeout_seconds == 2.5


def test_settings_reject_invalid_timeout():
    try:
        load_settings(
            {
                "APP_ENV": "test",
                "DATABASE_URL": "sqlite:///test.db",
                "REQUEST_TIMEOUT_SECONDS": "0",
            }
        )
    except ValueError as error:
        assert "between 0 and 60" in str(error)
    else:
        raise AssertionError("expected invalid timeout to fail")
~~~

In a pytest project, use pytest.raises(ValueError) for the second test. The important design point is that configuration parsing is a pure function of the supplied mapping, which makes tests deterministic and avoids changing the developer machine's environment.

## 22. Practical lab: write an incident runbook

A runbook should be actionable during stress. Example template:

~~~markdown
# Runbook: elevated API error rate

## Trigger
The 5-minute server error ratio exceeds the service alert threshold.

## First checks
1. Confirm the alert and compare the current rate with the normal baseline.
2. Check deployment history and identify the current build/commit.
3. Inspect request latency, error classes, database health, and dependency status.
4. Use request IDs to follow representative failures through logs and traces.

## Mitigation
1. If a recent release correlates with the failure, stop the rollout.
2. Roll back to the last known-good immutable artifact when safe.
3. If a dependency is degraded, apply the documented timeout/circuit-breaker behavior.
4. Do not replay non-idempotent jobs until their completion state is known.

## Recovery
1. Confirm readiness and error rate return to normal.
2. Check queue backlog and database consistency.
3. Communicate status and preserve relevant evidence.

## Follow-up
Record timeline, customer impact, root causes, contributing factors,
what worked, and specific prevention actions with owners.
~~~

A runbook must be adapted to the actual service: alert thresholds, dashboards, commands, access roles, rollback process, escalation contacts, and data-recovery steps should be verified before an incident.

## 23. Backup, restore, and recovery objectives

- **RPO (Recovery Point Objective):** the maximum acceptable amount of data loss measured in time.
- **RTO (Recovery Time Objective):** the target time to restore service after a disruption.

For example, an RPO of 15 minutes means the recovery strategy must limit data loss to roughly the most recent 15 minutes. An RTO of 2 hours means service should be restored within that target. These are business requirements, not values to guess.

A backup strategy must specify frequency, retention, encryption, access control, off-site or separate-account storage, integrity checks, and restoration steps. Schedule restore drills and record measured RPO/RTO. A successful backup job alone does not prove recoverability.

## 24. Security and reliability review checklist

- [ ] Required configuration is parsed and validated at startup.
- [ ] Secrets are external, least-privileged, auditable, and rotatable.
- [ ] Sensitive data is redacted from logs and telemetry.
- [ ] Authentication and authorization are checked server-side.
- [ ] SQL is parameterized and file paths are constrained.
- [ ] External calls have timeouts and bounded response sizes.
- [ ] Retries are bounded and safe for the operation.
- [ ] Queues, caches, uploads, and worker pools have limits.
- [ ] Dependencies and build artifacts are reviewed.
- [ ] Migrations are tested for deployment compatibility.
- [ ] Liveness, readiness, and graceful shutdown are implemented.
- [ ] Backups are restored in scheduled drills.
- [ ] Rollback and incident runbooks are tested.

## 25. Additional common mistakes

- Treating a green CI run as proof of production safety.
- Logging an exception object that contains credentials or full URLs with secrets.
- Using one health endpoint for both liveness and readiness.
- Retrying writes after a timeout without checking idempotency.
- Making dashboards depend on high-cardinality labels.
- Removing an old database column before old application instances are gone.
- Assuming a container is automatically secure.
- Having backups without restore drills or a defined RPO/RTO.
- Keeping incident procedures only in one person's memory.

## 26. Mastery exercises

**Level 1 — Beginner**
1. Move a hard-coded setting into an environment variable.
2. Explain why a secret must not be logged.
3. Explain liveness versus readiness.

**Level 2 — Intermediate**
1. Build a typed settings loader and test invalid values.
2. Add request IDs to structured log records.
3. Add timeouts and maximum response sizes to an HTTP client.

**Level 3 — Advanced**
1. Design an expand-and-contract database migration.
2. Define bounded retry behavior for an idempotent and a non-idempotent operation.
3. Write a backup/restore plan with RPO and RTO.

**Level 4 — Interview**
1. What does immutable deployment artifact mean?
2. Why is a timeout not proof that a remote operation failed?
3. Why should liveness avoid depending on every downstream service?
4. Explain the difference between logs, metrics, and traces.
5. How do you roll out a schema change when old and new application versions overlap?

**Level 5 — Real-world capstone**
Prepare a small Python API for staging. Include validated configuration, secret handling, structured observability, request timeouts, resource limits, dependency scanning, CI tests, a built artifact, health/readiness endpoints, a backward-compatible migration, backup/restore drill, rollback instructions, and an incident runbook. Demonstrate one failure scenario and show evidence of recovery.

## Chapter 25 summary

Production engineering is the discipline of making software safe to operate and change. Reliable systems validate configuration, protect secrets, bound external work, expose useful telemetry, deploy immutable artifacts, evolve schemas compatibly, and rehearse recovery. A checklist helps, but tested operational procedures and measured recovery are the evidence that a service is ready.

