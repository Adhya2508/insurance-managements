
from insurance.models import Claim
from insurance.repositories.claim_repository import ClaimRepository
from insurance.repositories.policy_repository import PolicyRepository


class ClaimService:

    VALID_STATUSES = ["Pending", "Approved", "Rejected"]

    def __init__(self, session):
        self.session = session
        self.claim_repository = ClaimRepository(session)
        self.policy_repository = PolicyRepository(session)

    def create_claim(self, data):
        try:
            policy = self.policy_repository.get_policy(data.policy_id)

            if not policy:
                raise LookupError("Policy not found")

            if policy.status != "ACTIVE":
                raise ValueError("Policy is not active")

            if not policy.start_date <= data.claim_date <= policy.end_date:
                raise ValueError("Claim date is outside policy coverage period")

            if data.claim_amount <= 0:
                raise ValueError("Claim amount must be greater than zero")

            if data.claim_amount > policy.sum_insured:
                raise ValueError("Claim amount exceeds policy coverage limit")

            claim = Claim(
                policy_id=data.policy_id,
                claim_date=data.claim_date,
                claim_type=data.claim_type,
                claim_amount=data.claim_amount,
                description=data.description,
                status="Pending"
            )

            self.claim_repository.create_claim(claim)
            self.session.commit()

            return claim

        except Exception:
            self.session.rollback()
            raise

    def get_claim(self, claim_id):
        claim = self.claim_repository.get_claim(claim_id)

        if not claim:
            raise LookupError("Claim not found")

        return claim

    def get_claims(self):
        return self.claim_repository.get_claims()

    def get_claims_by_policy(self, policy_id):
        policy = self.policy_repository.get_policy(policy_id)

        if not policy:
            raise LookupError("Policy not found")

        return self.claim_repository.get_claims_by_policy(policy_id)

    def update_claim_status(self, claim_id, new_status):
        try:
            claim = self.claim_repository.get_claim(claim_id)

            if not claim:
                raise LookupError("Claim not found")

            if claim.status != "Pending":
                raise ValueError("Only pending claims can be updated")

            if new_status not in ["Approved", "Rejected"]:
                raise ValueError("Invalid claim status")

            claim.status = new_status

            self.claim_repository.update_claim(claim)
            self.session.commit()

            return claim

        except Exception:
            self.session.rollback()
            raise
