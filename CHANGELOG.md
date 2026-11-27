# Changelog

All notable changes to AutoSRE are written here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions: [Semantic Versioning](https://semver.org/). While the major number is 0,
a breaking change raises the MINOR number. See `scripts/version.py` for the rules.

How to release: `python3 scripts/version.py bump minor|patch`, fill in the new
section below, run the tests, commit, then `git tag -a vX.Y.Z -m "AutoSRE X.Y.Z"`.

## [Unreleased]

### Changed

- Backend restructured into a modular monolith (plan deliverable D1). Code now lives in domain modules under
  `backend/app/`: `common`, `incidents`, `ingestion`, `detection`, `diagnosis`, `decision`, `execution`,
  `verification`, `learning`, `people`, `reporting`, `simulation` and `scheduler`. No behaviour change: the
  OpenAPI schema, the database DDL and the Celery configuration are identical to 0.2.1, and the same 759 tests pass.
- **Breaking for deployments:** the Celery app is now `app.common.celery_app` (was `app.worker.celery_app`).
  `docker-compose.yml` and `k8s/` are updated. Celery task names are unchanged, so queued tasks still run.
- **Breaking for code that imports the backend:** every module path changed (for example
  `app.services.llm_client` is now `app.common.llm_client`).
- Models are registered by `app/model_registry.py`, which `app/__init__.py` imports.
- `app.common.async_run` no longer imports domain modules. Modules with loop-bound singletons register a reset
  hook with `register_loop_reset`. The manual self-check moved to `backend/scripts/check_async_run.py`.

### Removed

Dead code: nothing in the running app (API, Celery tasks, Alembic, scripts) used it. 6,744 lines removed.
The OpenAPI schema, the database DDL and the Celery configuration are unchanged.

- 8 backend modules no entry point imported: `common/transactions.py`, `decision/risk_weighted_actions.py`,
  `decision/runbook_registry.py`, `incidents/deduplication.py`, `ingestion/alert_deduplication.py`,
  `learning/operator_feedback.py` (wrote a local JSONL file; the learning engine uses the database),
  `simulation/llm_scenario_generator.py` and `simulation/what_if_simulator.py`.
- 29 functions, methods and Pydantic schemas used by no production code (some only by their own tests), for example
  `ActionSelector.select_best`, the `EventLogger.log_*` helpers and `OnCallFinder.check_engineer_on_call`.
- The tests for that code: 194 tests. 565 tests pass, 2 skipped.
- 5 settings no code read: `llm_timeout`, `prometheus_scrape_interval`, `action_timeout`, `worker_concurrency`,
  `retry_backoff_seconds`. **If your `.env` file sets one of them (`AUTOSRE_LLM_TIMEOUT`, ...), delete that line**:
  pydantic-settings rejects unknown keys in `.env` and the app does not start.
- 5 manual scripts in `backend/` (`test_full_workflow.py`, `test_hypothesis_direct.py`, `test_llm_integration.py`,
  `test_quick_incident.py`, `test_without_services.py`) and the outdated `project_structure.txt`.
- Frontend: the unused `api.createIncident` call and the `CreateIncidentRequest` and `AnalyzeResponse` types.
- The `app.simulation` package no longer re-exports its modules (nothing imported them from there).

### Added

- `import-linter` contracts in `backend/pyproject.toml`: `app.common` imports no domain module, and only the
  composition roots import `app.main`. Run `lint-imports` from `backend/`.

## [0.2.1] - 2026-11-26

### Added

- `parameters_for()` on `ActionSelector` (builds fresh action parameters for a service).
- Test that fails if a Celery task module is not imported by `app/worker/tasks/__init__.py`.
- 6 new backend tests (759 pass, 2 skipped).

### Fixed

- Similarity skip (LLM not called) left the incident in `pending_approval` with no Action, so nothing could be approved.
  It now reuses the action that fixed the past incident (parameters rebuilt for the new service, approval always
  required, PolicyEngine applied). If no safe action exists, the incident is escalated with a reason.
- A dry-run action was recorded in the learning engine as a correct diagnosis. Dry runs are no longer recorded.

### Known issues (not fixed in 0.2.1)

- The incident is set to RESOLVED right after execution, before post-action verification ends.
  See `H3` in the local review backlog. It needs a design decision (new `verifying` status).
- All issues listed under 0.2.0 still apply.


## [0.2.0] - 2026-11-19

This release renames the project, moves the Claude integration to a current model,
and makes the frontend and backend run together. **It is a breaking release:
existing installs must follow "Migrating from the previous name (AIRRA)" in
`README.md`.**

### Changed

- **BREAKING: project renamed from AIRRA to AutoSRE.**
  - Environment variable prefix `AIRRA_` is now `AUTOSRE_`. Old names are ignored with no error.
  - Postgres database and role `airra` are now `autosre`.
  - Redis key prefix `airra:` is now `autosre:`.
  - Demo metric names `airra_demo_*` are now `autosre_demo_*`.
  - Stored values `airra_monitor` and `airra-bot` are now `autosre_monitor` and `autosre-bot`.
  - Operator feedback file fields `airra_*` are now `autosre_*`.
  - Container names, the external Docker network, the Kubernetes namespace, Secret and
    ConfigMap names, and the Grafana dashboard uid and file names.
  - The Alertmanager dev token is now `autosre-alertmanager-webhook-dev-secret`.
- **Claude integration** (`backend/app/services/llm_client.py`):
  - Default model is `claude-haiku-5-5` (was `claude-3-5-sonnet-20241022`). It is the cheapest current model.
  - Anthropic SDK pin is `anthropic>=2.0.0,<3` (was `>=0.18.1`).
  - The client no longer sends `temperature`. The current API rejects it.
  - New setting `AUTOSRE_LLM_EFFORT` (`low`, `medium`, `high`; default `low`).
  - `AUTOSRE_LLM_MAX_TOKENS` default is 8192 (was 4096). The incident generator uses 1500 (was 500).
  - A non-Claude model name with the `anthropic` provider now falls back to `claude-haiku-5-5` with a warning.
- LLM prompts and fixed remediation text use a short on-call tone. The output schema is unchanged.
- Frontend: new logo and favicon, teal and indigo palette, page titles, reworded text.
- Frontend proxy retries GET requests only (a retried POST could run an action twice).
- `README.md` rewritten: introduction, problem statement, architecture, migration notes.
- Docker Compose and Kubernetes now give the frontend `BACKEND_API_URL` (and, in Kubernetes, the API key).

### Added

- `LLMRefusalError` and a `stop_reason` field on `LLMResponse`. A refused request is now an explicit error.
- `POST /api/v1/incidents/{id}/escalate` and `POST /api/v1/incidents/{id}/feedback`
  (the email-link page already had buttons for them).
- Alembic baseline migration `0001_baseline` (pgvector extension, all tables, HNSW index).
- Frontend `src/lib/` (`api.ts`, `api-client.ts`, `utils.ts`). **Rebuilt from how the pages use it; not the original files.**
- `.dockerignore` files, `frontend/public/`.
- Single-source versioning: `VERSION`, `scripts/version.py`, this changelog.
- `scripts/loadtest/load.py`, a small load test for the read endpoints.
- 21 new backend tests (753 pass, 2 skipped), including a test that fails if the version strings drift apart.

### Fixed

- `next.config.js` rewrote `/api/*` straight to the backend (no `/v1`, no API key) and bypassed the proxy route.
- The proxy route used the Next.js 14 `params` type, so `next build` failed on Next.js 15.
- `GET /incidents/{id}/timeline` returned 500.
- `POST /incidents` returned 500 after saving when the Celery queue was down.
- The Anthropic client raised `TypeError` on a fresh install (SDK 2.x has no `temperature`).
- `docker compose up` could not start: `db-migrate` needs an `alembic/versions/` folder.
- `frontend/Dockerfile` copied a `public/` folder that did not exist.
- `init_db()` now creates the `vector` extension and the `users` table.
- `.gitignore` hid `frontend/src/lib/`, `.dockerignore`, and Alembic migrations.
- Two lint errors in `frontend/src/app/engineers/page.tsx`.

### Removed

- CI and codecov badges that pointed at the previous owner's repository (the repo has no workflows).
- The `rewrites()` rule in `frontend/next.config.js`.

### Security

- Nothing in the access model changed. See "Known issues" below.

### Known issues (not fixed in 0.2.0)

Tracked in detail in `plan/PROJECT_PLAN.md`.

- The frontend proxy adds the API key for every visitor. Anyone who can open the UI can approve and run actions.
- The approver name in an approval is free text. The audit log cannot prove who approved.
- Two simultaneous approve or execute calls can both pass the status check.
- Weak default secrets are accepted in production (JWT key, Alertmanager token).
- The incident WebSocket stream has no authentication.
- All browser users share one rate-limit bucket (5 LLM calls and 30 writes per minute in total).
- Not run on real PostgreSQL, Redis, Celery, or in a browser. See the plan.

## [0.1.0] - 2026-11-04

- Initial import of the project (under the name AIRRA).
