"""Echo routes are disabled until their production trigger is approved."""

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/echoes", tags=["echoes"])


@router.post("")
async def create_echo() -> None:
    raise HTTPException(
        status_code=501,
        detail={
            "code": "DECISION_REQUIRED",
            "decisions": ["Echo production trigger", "individual drain caps"],
        },
    )
