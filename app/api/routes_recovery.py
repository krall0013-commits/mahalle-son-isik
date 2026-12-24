"""Recovery endpoint kept unavailable until LostBag item selection is specified."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/recovery", tags=["recovery"])


@router.post("/lost-bags/{lost_bag_id}/recover")
async def recover_lost_bag(lost_bag_id: UUID) -> None:
    del lost_bag_id
    raise HTTPException(
        status_code=501,
        detail={
            "code": "DECISION_REQUIRED",
            "decisions": [
                "item selection behavior when the target slot count is exceeded"
            ],
        },
    )
