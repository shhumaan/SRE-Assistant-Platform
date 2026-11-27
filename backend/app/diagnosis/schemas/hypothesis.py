"""Pydantic schemas for Hypothesis API requests and responses."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HypothesisBase(BaseModel):
    """Base schema with common fields."""

    description: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1, max_length=100)
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    evidence: dict = Field(default_factory=dict)
    supporting_signals: list[str] = Field(default_factory=list)


class HypothesisResponse(HypothesisBase):
    """Schema for hypothesis responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    incident_id: UUID
    rank: int
    llm_model: str
    validated: bool
    validation_feedback: str | None = None
    created_at: datetime
