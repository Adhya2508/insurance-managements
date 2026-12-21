
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from insurance.models.base import Base

if TYPE_CHECKING:
    from insurance.models.home import Home


class Homeowner(Base):
    __tablename__ = "hi_homeowners"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    homes: Mapped[list["Home"]] = relationship(back_populates="owner")
