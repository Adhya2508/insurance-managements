
from sqlalchemy import select
from sqlalchemy.orm import Session

from insurance.models import Claim


class ClaimRepository:

    def __init__(self, session: Session):
        self.session = session

    def create_claim(self, claim):
        self.session.add(claim)
        self.session.flush()
        return claim

    def get_claim(self, claim_id):
        return self.session.get(Claim, claim_id)

    def get_claims(self):
        stmt = select(Claim).order_by(Claim.claim_id)

        return list(self.session.scalars(stmt).all())

    def get_claims_by_policy(self, policy_id):
        stmt = (
            select(Claim)
            .where(Claim.policy_id == policy_id)
            .order_by(Claim.claim_id)
        )

        return list(self.session.scalars(stmt).all())

    def update_claim(self, claim):
        self.session.flush()
        return claim
