"""Run lifecycle and checkpoint API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Run
from app.db.session import get_session
from app.domain.rules import DomainValidationError
from app.domain.verifier import RunStatus
from app.repositories.runs import (
    CheckpointBudgetError,
    DuplicateCheckpointError,
    RunNotActiveError,
    RunNotFoundError,
    append_checkpoint_batch,
    create_run,
)
from app.schemas.runs import (
    CheckpointBatchRequest,
    CheckpointBatchResponse,
    RunResponse,
    RunStartRequest,
)

router = APIRouter(prefix="/runs", tags=["runs"])


def _run_response(run: Run) -> RunResponse:
    return RunResponse(
        run_id=run.id,
        owner_id=run.owner_id,
        status=run.status,
        verification_status=run.verification_status,
        created_at_utc_ms=run.created_at_utc_ms,
        expires_at_utc_ms=run.expires_at_utc_ms,
    )


@router.post("", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
async def start_run(
    request: RunStartRequest, session: AsyncSession = Depends(get_session)
) -> RunResponse:
    async with session.begin():
        run = await create_run(session, request.owner_id, request.ttl_ms)
    return _run_response(run)


@router.get("/{run_id}", response_model=RunResponse)
async def get_run(
    run_id: uuid.UUID,
    owner_id: str,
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
    owner_id: str,
    session: AsyncSession = Depends(get_session),
) -> CheckpointBatchResponse:
    try:
        async with session.begin():
            saved_count = await append_checkpoint_batch(
                session, run_id, owner_id, request.checkpoints
            )
    except RunNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (RunNotActiveError, CheckpointBudgetError, DuplicateCheckpointError) as error:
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


@router.post("/{run_id}/finish")
async def finish_run(run_id: uuid.UUID) -> Response:
    del run_id
    raise HTTPException(
        status_code=501,
        detail={
            "code": "DECISION_REQUIRED",
            "decisions": [
                "canonical request JSON and hash algorithm",
                "finish verification/event schema",
            ],
        },
    )
