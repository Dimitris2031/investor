from __future__ import annotations

from datetime import date, datetime, timezone
from typing import List, Literal, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, PositiveFloat, validator


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LinkedAccountCreate(BaseModel):
    provider: str = Field(..., example="Plaid")
    account_mask: str = Field(..., example="1234")
    account_type: Literal["checking", "savings", "credit"]


class LinkedAccount(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    provider: str
    account_mask: str
    account_type: Literal["checking", "savings", "credit"]
    linked_at: datetime = Field(default_factory=utcnow)


class RoundUpRule(BaseModel):
    mode: Literal["nearest", "multiplier", "flat"] = "nearest"
    multiplier: Optional[int] = Field(
        default=None,
        ge=1,
        description="Applicable when mode is 'multiplier'",
    )
    flat_amount: Optional[PositiveFloat] = Field(
        default=None,
        description="Applicable when mode is 'flat'",
    )

    @validator("multiplier", always=True)
    def validate_multiplier(cls, multiplier: Optional[int], values: dict) -> Optional[int]:
        if values.get("mode") == "multiplier" and multiplier is None:
            raise ValueError("multiplier must be provided when mode is 'multiplier'")
        return multiplier

    @validator("flat_amount", always=True)
    def validate_flat_amount(
        cls, flat_amount: Optional[PositiveFloat], values: dict
    ) -> Optional[PositiveFloat]:
        if values.get("mode") == "flat" and flat_amount is None:
            raise ValueError("flat_amount must be provided when mode is 'flat'")
        return flat_amount


class RoundUpCreate(BaseModel):
    description: str = Field(..., example="Coffee shop purchase")
    amount: PositiveFloat = Field(..., example=4.65)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    rule: RoundUpRule = Field(default_factory=RoundUpRule)


class TransactionEvent(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    description: str
    amount: PositiveFloat
    currency: str = Field(default="USD", min_length=3, max_length=3)
    occurred_at: datetime = Field(default_factory=utcnow)


class RoundUp(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    transaction_id: UUID
    purchase_amount: float
    roundup_amount: float
    currency: str
    status: Literal["pending", "invested"] = "pending"
    created_at: datetime = Field(default_factory=utcnow)


class RoundUpResponse(BaseModel):
    total_pending: float
    currency: str
    roundups: List[RoundUp]


class InvestmentRequest(BaseModel):
    portfolio_id: str
    roundup_ids: List[UUID]


class InvestmentInstruction(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    portfolio_id: str
    amount: float
    created_at: datetime = Field(default_factory=utcnow)
    status: Literal["queued", "executed"] = "queued"


class Portfolio(BaseModel):
    id: str
    name: str
    description: str
    risk_level: Literal["conservative", "balanced", "growth"]
    weights: dict
    expected_return: float


class GoalUpsert(BaseModel):
    id: Optional[UUID]
    name: str
    target_amount: PositiveFloat
    current_amount: float = 0.0
    due_date: Optional[date]


class Goal(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    target_amount: float
    current_amount: float
    due_date: Optional[date]
    created_at: datetime = Field(default_factory=utcnow)


class TaxReport(BaseModel):
    year: int
    total_contributions: float
    total_gains: float
    recommendations: List[str]


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    roundups_processed_today: int
