# 04_23 — AI-Enabled Backend

**Level:** L5. **Stack:** FastAPI, provider SDK behind an adapter, Pydantic, pytest.

## Goal
Integrate a model API as an unreliable external dependency with measurable quality, cost, and latency.

## Requirements
- Encapsulate provider calls behind a small interface.
- Validate inputs and outputs at runtime.
- Apply timeouts, request budgets, bounded retries, and rate limits.
- Treat model output as untrusted; never bypass authorization or execute arbitrary output.
- Version prompts/configuration and maintain an evaluation dataset.
- Measure task-specific quality; use deterministic fake-provider tests.
- Protect personal data and redact sensitive logs.

## Acceptance criteria
- [ ] Provider failures and malformed output are tested.
- [ ] Model output cannot directly authorize sensitive actions.
- [ ] Evaluation cases and limitations are documented.
- [ ] Cost/latency and request budgets are visible.
- [ ] Secrets remain outside source control.

## Stretch
Add retrieval over trusted documents with source attribution and prompt-injection tests.
