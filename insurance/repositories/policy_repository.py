
from sqlalchemy import select
from sqlalchemy.orm import Session

from insurance.models import Policy, Home, Homeowner


class PolicyRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_home(self, home_id):
        return self.session.get(Home, home_id)

    def get_policy(self, policy_id):
        return self.session.get(Policy, policy_id)

    def get_policy_by_number(self, policy_number):
        stmt = select(Policy).where(
            Policy.policy_number == policy_number
        )

        return self.session.scalar(stmt)

    def get_active_policy(self, home_id):
        stmt = select(Policy).where(
            Policy.home_id == home_id,
            Policy.status == "ACTIVE"
        )

        return self.session.scalar(stmt)

    def create_policy(self, policy):
        self.session.add(policy)
        self.session.flush()
        return policy

    def get_policy_details(self, policy_id):
        stmt = (
            select(Policy, Home.city, Homeowner.name)
            .join(Home, Policy.home_id == Home.id)
            .join(Homeowner, Home.owner_id == Homeowner.id)
            .where(Policy.id == policy_id)
        )

        return self.session.execute(stmt).first()

    def get_policies(self, owner_id=None, status=None):
        stmt = (
            select(Policy)
            .join(Home, Policy.home_id == Home.id)
        )

        if owner_id is not None:
            stmt = stmt.where(Home.owner_id == owner_id)

        if status is not None:
            stmt = stmt.where(Policy.status == status)

        stmt = stmt.order_by(Policy.id)

        return list(self.session.scalars(stmt).all())

    def update_policy(self, policy):
        self.session.flush()
        return policy
