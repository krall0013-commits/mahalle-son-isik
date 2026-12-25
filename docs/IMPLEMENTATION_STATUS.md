# Implementation Status — Mahalle: Son Işık

**Snapshot commit:** `496d1f290b4c9cf3e938ecc9b487ea691705ef60` (mobile scaffold snapshot)  
**Branch:** `mobile-kmp-skeleton` (based on `glowing-chainsaw`)  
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


## 8. Mobile client foundation (new, separate slice)

**Decision:** Kotlin Multiplatform + Compose Multiplatform, accepted by the user on 2026-12-25.

**Implementation branch:** `mobile-kmp-skeleton`  
**Base backend branch:** `glowing-chainsaw` at `fe578be2a48eb3da2a57bd19bc021c563b8a3b3b`  
**Mobile scaffold commit:** `496d1f290b4c9cf3e938ecc9b487ea691705ef60`  
**Pull request:** not created yet.

Repository additions:
- `mobile/composeApp`: common Compose UI and Kotlin/Native framework entry point.
- `mobile/androidApp`: Android launcher application.
- `mobile/iosApp`: SwiftUI host source.
- `mobile/gradle`: pinned Kotlin, Compose, and Android Gradle plugin versions.
- `.github/workflows/mobile-ci.yml`: Android debug app and iOS Simulator framework build jobs.

**Scope boundary:** non-interactive app shell only. No gameplay, local simulation, offline checkpoint chain/persistence, authentication, network client, Recovery flow, or unresolved product decision was implemented. The iOS SwiftUI host source exists, but an Xcode project/workspace and signing configuration have not been generated.

**Verification status at this record:** Mobile CI run `51749122586` was queued when checked. Android/iOS build results are therefore **PENDING / NOT YET VERIFIED**. No local Android or Xcode build was run in this work session. The existing backend CI runs `51748055757` and `51748061616` for backend commit `fe578be2...` completed successfully; they do not validate the mobile code.

This mobile slice is separate from backend completion and does not authorize gameplay or later product slices.


## 9. Playable Compose prototype (separate proposed implementation)

**User decision:** Prototype scope accepted on 2026-12-25.  
**Branch:** `playable-compose-prototype`  
**Pull request:** [#3](https://github.com/krall0013-commits/mahalle-son-isik/pull/3) — OPEN / DRAFT / NOT MERGED.

The branch adds a local-only Compose Canvas prototype:
- one dark street scene and continuous touch/drag player movement (no teleport to tap);
- Anı Feneri toggle with provisional light drain;
- a historical cable route with three sequential waypoints;
- generator interaction and one lamp lit for the current app session only.

Explicitly excluded: account, server, API, online sync, LostBag/recovery, asynchronous interaction, co-op, and payments.

**Verification (evidence separation — do not collapse):**

| Check | Status | Evidence |
| --- | --- | --- |
| Android JVM unit tests (`:composeApp:jvmTest`) | **SUCCESS** | Mobile CI run [51807676373](https://github.com/krall0013-commits/mahalle-son-isik/actions/runs/51807676373) on commit in the `44d67a46…` / `44f85fd0…` line; job step `StreetLogic unit tests (jvm)` succeeded. |
| Android debug build (`:androidApp:assembleDebug`) | **SUCCESS** | Same Mobile CI run `51807676373`; `BUILD SUCCESSFUL`. SDK `platforms;android-37.2` / `compileSdk` minorApiLevel 2 retained. |
| iOS Simulator framework (`linkDebugFrameworkIosSimulatorArm64`) | **NOT VERIFIED** | In run `51807676373` the iOS job was cancelled / never completed a successful framework link. No green iOS job log is claimed. |
| Real-device testing | **NOT RUN** | — |
| Five-player observation test | **NOT RUN** | — |
| Fun / playability hypothesis | **NOT VERIFIED** | CI build success is not playtest evidence. |

**Governance:** PR #3 stays draft and unmerged. Backend CI success on other commits does not count as mobile verification. Adding prototype code to the repository is not, by itself, proof of build success or that the entertainment hypothesis holds; Android CI success is recorded above as a separate, limited claim.
