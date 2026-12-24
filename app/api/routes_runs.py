"""Run lifecycle and checkpoint API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import authenticated_player_id
from app.db.models import Run
from app.db.session import get_session
from app.domain.rules import DomainValidationError
from app.domain.verifier import RunStatus, VerificationStatus
from app.repositories.finish import (
    IdempotencyConflictError,
    RunAlreadyTerminalError,
    finish_payload_hash,
    finish_run_atomically,
)
from app.repositories.finish import RunNotFoundError as FinishRunNotFoundError
from app.repositories.runs import (
    CheckpointBudgetError,
    CheckpointSequenceError,
    DuplicateCheckpointError,
    RunNotActiveError,
    RunNotFoundError,
    append_checkpoint_batch,
    create_run,
)
from app.schemas.runs import (
    CheckpointBatchRequest,
    CheckpointBatchResponse,
    FinishRequest,
    FinishResponse,
    RunResponse,
    RunStartRequest,
)

router = APIRouter(prefix="/runs", tags=["runs"])


def _run_response(run: Run) -> RunResponse:
    return RunResponse(
        run_id=run.id,
        status=run.status,
        verification_status=run.verification_status,
        created_at_utc_ms=run.created_at_utc_ms,
        expires_at_utc_ms=run.expires_at_utc_ms,
    )


@router.post("", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
async def start_run(
    request: RunStartRequest,
    owner_id: str = Depends(authenticated_player_id),
    session: AsyncSession = Depends(get_session),
) -> RunResponse:
    async with session.begin():
        run = await create_run(session, owner_id, request.ttl_ms)
    return _run_response(run)


@router.get("/{run_id}", response_model=RunResponse)
async def get_run(
    run_id: uuid.UUID,
    owner_id: str = Depends(authenticated_player_id),
    session: AsyncSession = Depends(get_session),
) -> RunResponse:
    run = await session.scalar(
        select(Run).where(Run.id == run_id, Run.owner_id == owner_id)
    )
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    return _run_response(run)


@router.post(
    "/{run_id}/checkpoints",
    response_model=CheckpointBatchResponse,
    status_code=status.HTTP_200_OK,
)
async def add_checkpoints(
    run_id: uuid.UUID,
    request: CheckpointBatchRequest,
    owner_id: str = Depends(authenticated_player_id),
    session: AsyncSession = Depends(get_session),
) -> CheckpointBatchResponse:
    try:
        async with session.begin():
            saved_count = await append_checkpoint_batch(
                session, run_id, owner_id, request.checkpoints
            )
    except RunNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (
        RunNotActiveError,
        CheckpointBudgetError,
        CheckpointSequenceError,
        DuplicateCheckpointError,
    ) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except DomainValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except IntegrityError as error:
        raise HTTPException(
            status_code=409, detail="checkpoint key conflicts with persisted data"
        ) from error
    return CheckpointBatchResponse(
        run_id=run_id, persisted_count=saved_count, accepted=True
    )


@router.post("/{run_id}/finish", response_model=FinishResponse)
async def finish_run(
    run_id: uuid.UUID,
    request: FinishRequest,
    owner_id: str = Depends(authenticated_player_id),
    session: AsyncSession = Depends(get_session),
) -> FinishResponse:
    try:
        result = await finish_run_atomically(
            session=session,
            run_id=run_id,
            owner_id=owner_id,
            finish_request_id=request.finish_request_id,
            request_hash=finish_payload_hash(
                run_id, request.terminal_status, request.payload
            ),
            terminal_status=request.terminal_status,
            payload=request.payload,
        )
    except FinishRunNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except IdempotencyConflictError as error:
        raise HTTPException(
            status_code=409,
            detail={"code": "IDEMPOTENCY_KEY_CONFLICT"},
        ) from error
    except RunAlreadyTerminalError as error:
        raise HTTPException(
            status_code=409,
            detail={"code": "RUN_ALREADY_TERMINAL"},
        ) from error
    except DomainValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return FinishResponse(
        run_id=uuid.UUID(result["run_id"]),
        status=RunStatus(result["status"]),
        verification_status=VerificationStatus(result["verification_status"]),
        finished_at_utc_ms=result["finished_at_utc_ms"],
        payload=result["payload"],
    )
