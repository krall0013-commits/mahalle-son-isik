# Implementation Status — Mahalle: Son Işık

**Snapshot commit:** `ccdd20a621c9321c41c5439cb1f1449c40126597`  
**Branch:** `glowing-chainsaw`  
**Pull request:** [#1](https://github.com/krall0013-commits/mahalle-son-isik/pull/1) — OPEN  
**Record date:** 2026-12-25

## 1. Evidence boundary

This document records repository contents and CI evidence visible at the snapshot commit. Repository presence, CI success, product approval, and production readiness are separate claims.

- A file existing in the repository does not prove that its behavior is complete.
- A green CI run proves only the checks executed by that run.
- No merge, release, stage closure, or independent audit is asserted here.
- Items whose behavior depends on an unresolved product decision remain deferred.

## 2. Repository inventory

The current repository contains:

- FastAPI application entry point and authenticated API routes:
  - `app/main.py`
  - `app/auth.py`
  - `app/api/routes_runs.py`
  - `app/api/routes_recovery.py`
  - `app/api/routes_map.py`
- Domain modules:
  - `app/domain/clock.py`
  - `app/domain/idempotency.py`
  - `app/domain/rules.py`
  - `app/domain/verifier.py`
- Persistence and repositories:
  - `app/db/models.py`
  - `app/db/session.py`
  - `app/repositories/runs.py`
  - `app/repositories/finish.py`
  - `app/repositories/recovery.py`
- Schemas:
  - `app/schemas/common.py`
  - `app/schemas/runs.py`
  - `app/schemas/recovery_map.py`
- Worker:
  - `app/worker/arq_settings.py`
  - `app/worker/expire_runs.py`
- Alembic revisions:
  - `0001_initial_v0_2_3.py`
  - `0002_recovery_inventory.py`
  - `0003_recovery_key_and_echoes.py`
- Tests under `tests/unit`, `tests/integration`, and `tests/acceptance`.

This is an inventory, not a declaration that every listed component is production-ready.

## 3. CI evidence at the snapshot

The latest reported CI runs for commit `ccdd20a6…` are:

- [Run #43](https://github.com/krall0013-commits/mahalle-son-isik/actions/runs/51744926018) — success.
- [Run #44](https://github.com/krall0013-commits/mahalle-son-isik/actions/runs/51744931719) — success.

The #43 job log records Ruff, Ruff format, Mypy, and pytest completion. Mypy reported no issues in 27 source files. Pytest collected 50 tests and reported **50 passed, 4 warnings**. The integration run used PostgreSQL and Redis testcontainers.

The log includes a PostgreSQL Alembic upgrade-to-head test and three Recovery tests:
- successful recovery, idempotent replay, and already-recovered rejection;
- insufficient-capacity / no-mutation behavior under the deferred selection rule;
- decision-required behavior when item selection is needed.

These results do **not** establish that migration downgrade/rollback was tested, that five separately specified Recovery regression tests exist, or that schema dumps and a complete database-constraint review have been produced.

## 4. Open validation work

The following remain separate work items and must not be marked complete without their own evidence:

1. PostgreSQL migration downgrade/rollback validation.
2. Completion and evidence for the full five-test Recovery regression set.
3. Schema dumps from the tested database state.
4. Database constraint review against the approved schema and TDD.
5. Review of any remaining Run, Checkpoint, Finish, and Recovery schema edge cases within the authorized scope.

## 5. Deferred product decisions

The following are not to be implemented by inference:

- `IDEMPOTENCY_KEY_CONFLICT` behavior remains unchanged pending TDD v0.2.4.
- Echo production endpoint remains `501 / DECISION_REQUIRED`.
- Non-memory LostBag item-selection behavior remains a product decision.
- No new features or later development slices are authorized by this status record.

## 6. Current governance status

- PR #1 remains open; no merge is asserted.
- CI #43 and #44 are green for the recorded commit.
- The CI condition for the specifically authorized next validation tasks is met.
- Aşama 1 is not declared closed.
- Aşama 2–5 remain closed.
- Independent second audit has not started.
- No release or production-readiness claim is made.

## 7. Next sequence

1. Align README architecture and validation status with the repository and this record.
2. Complete the remaining authorized validation tasks.
3. Review findings and make only in-scope corrections.
4. Run CI again and record exact commit/run evidence.
5. Reassess phase status separately from technical test status.
