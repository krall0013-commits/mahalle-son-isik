"""Shared strict API schema configuration."""

from pydantic import BaseModel, ConfigDict


class StrictSchema(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
