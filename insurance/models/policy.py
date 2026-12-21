
from typing import TYPE_CHECKING
from datetime import date

from sqlalchemy import String, ForeignKey, Numeric, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from insurance.models.base import Base

if TYPE_CHECKING:
    from insurance.models.home import Home
    from insurance.models.claim import Claim


class Policy(Base):
    __tablename__ = "hi_policies"

    id: Mapped[int] = mapped_column(primary_key=True)

    home_id: Mapped[int] = mapped_column(
        ForeignKey("hi_homes.id"),
        nullable=False
    )

    policy_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    sum_insured: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    annual_premium: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(12),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    home: Mapped["Home"] = relationship(back_populates="policies")
    claims: Mapped[list["Claim"]] = relationship(back_populates="policy")
