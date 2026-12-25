"""Authenticated LostBag recovery API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import authenticated_player_id
from app.db.session import get_session
from app.repositories.recovery import (
    AlreadyRecoveredError,
    DecisionRequiredError,
    InsufficientBagCapacityError,
    LostBagNotFoundError,
    recover_lost_bag_atomically,
)
from app.schemas.runs import RecoveryRequest, RecoveryResponse

router = APIRouter(prefix="/recovery", tags=["recovery"])


@router.post("/lost-bags/{lost_bag_id}/recover")
async def recover_lost_bag(
    lost_bag_id: UUID,
    request: RecoveryRequest,
    player_id: str = Depends(authenticated_player_id),
    session: AsyncSession = Depends(get_session),
) -> RecoveryResponse:
    try:
        result = await recover_lost_bag_atomically(
            session,
            lost_bag_id,
            player_id,
            request.recovery_request_id,
        )
    except LostBagNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except AlreadyRecoveredError as error:
        raise HTTPException(
            status_code=409, detail={"code": "ALREADY_RECOVERED"}
        ) from error
    except InsufficientBagCapacityError as error:
        raise HTTPException(
            status_code=409, detail={"code": "INSUFFICIENT_BAG_CAPACITY"}
        ) from error
    except DecisionRequiredError as error:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "DECISION_REQUIRED",
                "detail": str(error),
            },
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail={"code": "IDEMPOTENCY_KEY_CONFLICT"},
        ) from error
    return RecoveryResponse(
        lost_bag_id=UUID(result["lost_bag_id"]),
        recovered_at_utc_ms=result["recovered_at_utc_ms"],
        recovered_item_count=result["recovered_item_count"],
        bag_slots=result["bag_slots"],
    )
