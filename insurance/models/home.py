
from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from insurance.models.base import Base

if TYPE_CHECKING:
    from insurance.models.homeowner import Homeowner
    from insurance.models.policy import Policy


class Home(Base):
    __tablename__ = "hi_homes"

    id: Mapped[int] = mapped_column(primary_key=True)

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("hi_homeowners.id"),
        nullable=False
    )

    address: Mapped[str] = mapped_column(String(160), nullable=False)
    city: Mapped[str] = mapped_column(String(60), nullable=False)

    rebuild_value: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    owner: Mapped["Homeowner"] = relationship(back_populates="homes")

    policies: Mapped[list["Policy"]] = relationship(back_populates="home")
