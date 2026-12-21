
from pydantic import BaseModel, ConfigDict, Field, field_validator
from decimal import Decimal


class OwnerCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=80)
    email: str = Field(min_length=3, max_length=120)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty")

        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()

        if value.count("@") != 1:
            raise ValueError("Invalid email")

        local, domain = value.split("@")

        if not local or not domain:
            raise ValueError("Invalid email")

        return value


class OwnerRead(BaseModel):
    id: int
    name: str
    email: str


class HomeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    address: str = Field(min_length=1, max_length=160)
    city: str = Field(min_length=1, max_length=60)
    rebuild_value: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

    @field_validator("address", "city")
    @classmethod
    def validate_strings(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty")

        return value


class HomeRead(BaseModel):
    id: int
    owner_id: int
    address: str
    city: str
    rebuild_value: str
