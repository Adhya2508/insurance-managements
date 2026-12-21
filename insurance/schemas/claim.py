
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ClaimCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_id: int = Field(gt=0)
    claim_date: date
    claim_type: Literal[
        "Fire",
        "Flood",
        "Theft",
        "Property Damage"
    ]
    claim_amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )
    description: str = Field(min_length=1)


class ClaimRead(BaseModel):
    claim_id: int
    policy_id: int
    claim_date: date
    claim_type: str
    claim_amount: str
    description: str
    status: str


class ClaimStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["Approved", "Rejected"]
