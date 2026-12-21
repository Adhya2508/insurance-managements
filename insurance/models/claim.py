
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, String, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from insurance.models.base import Base

if TYPE_CHECKING:
    from insurance.models.policy import Policy


class Claim(Base):
    __tablename__ = "hi_claims"

    claim_id: Mapped[int] = mapped_column(primary_key=True)

    policy_id: Mapped[int] = mapped_column(
        ForeignKey("hi_policies.id"),
        nullable=False
    )

    claim_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    claim_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    claim_amount: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(12),
        nullable=False,
        default="Pending"
    )

    policy: Mapped["Policy"] = relationship(back_populates="claims")
