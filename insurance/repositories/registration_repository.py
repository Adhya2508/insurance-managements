
from sqlalchemy import select
from sqlalchemy.orm import Session

from insurance.models import Homeowner, Home, Policy


class RegistrationRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_owner(self, owner_id):
        return self.session.get(Homeowner, owner_id)

    def get_owner_by_email(self, email):
        stmt = select(Homeowner).where(Homeowner.email == email)
        return self.session.scalar(stmt)

    def create_owner(self, owner):
        self.session.add(owner)
        self.session.flush()
        return owner

    def create_home(self, home):
        self.session.add(home)
        self.session.flush()
        return home

    def get_home(self, home_id):
        return self.session.get(Home, home_id)

    def get_homes(self, city=None):
        stmt = select(Home)

        if city:
            stmt = stmt.where(Home.city == city)

        stmt = stmt.order_by(Home.id)

        return list(self.session.scalars(stmt).all())

    def get_owner_homes(self, owner_id):
        stmt = select(Home).where(Home.owner_id == owner_id)
        return list(self.session.scalars(stmt).all())

    def get_active_policy_number(self, home_id):
        stmt = select(Policy.policy_number).where(
            Policy.home_id == home_id,
            Policy.status == "ACTIVE"
        )

        return self.session.scalar(stmt)
