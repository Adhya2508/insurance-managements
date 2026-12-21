
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PolicyCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_number: str = Field(min_length=1, max_length=30)
    sum_insured: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    start_date: date
    end_date: date

    @field_validator("policy_number")
    @classmethod
    def validate_policy_number(cls, value):
        value = value.strip().upper()

        if not value:
            raise ValueError("Policy number cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("End date must be after start date")

        return self


class PolicyRead(BaseModel):
    id: int
    home_id: int
    policy_number: str
    sum_insured: str
    annual_premium: str
    status: str
    start_date: date
    end_date: date
