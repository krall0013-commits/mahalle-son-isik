"""Recovery/map schemas are intentionally minimal until game state is specified."""

from app.schemas.common import StrictSchema


class DecisionRequiredResponse(StrictSchema):
    code: str
    detail: str
