
from decimal import Decimal, ROUND_HALF_UP

from insurance.models import Policy
from insurance.repositories.policy_repository import PolicyRepository


class PolicyService:

    def __init__(self, session):
        self.session = session
        self.repository = PolicyRepository(session)

    @staticmethod
    def calculate_premium(sum_insured):
        premium = sum_insured * Decimal("0.003")

        premium = premium.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        return max(premium, Decimal("1000.00"))

    def issue_policy(self, home_id, data):
        try:
            home = self.repository.get_home(home_id)

            if not home:
                raise LookupError("Home not found")

            if data.sum_insured > home.rebuild_value:
                raise ValueError("Sum insured cannot exceed rebuild value")

            existing_number = self.repository.get_policy_by_number(
                data.policy_number
            )

            if existing_number:
                raise FileExistsError("Policy number already exists")

            active_policy = self.repository.get_active_policy(home_id)

            if active_policy:
                raise FileExistsError("Home already has an active policy")

            premium = self.calculate_premium(data.sum_insured)

            policy = Policy(
                home_id=home_id,
                policy_number=data.policy_number,
                sum_insured=data.sum_insured,
                annual_premium=premium,
                status="ACTIVE",
                start_date=data.start_date,
                end_date=data.end_date
            )

            self.repository.create_policy(policy)
            self.session.commit()

            return policy

        except Exception:
            self.session.rollback()
            raise

    def get_policy(self, policy_id):
        result = self.repository.get_policy_details(policy_id)

        if not result:
            raise LookupError("Policy not found")

        policy, city, owner_name = result

        return {
            "id": policy.id,
            "home_id": policy.home_id,
            "policy_number": policy.policy_number,
            "sum_insured": format(policy.sum_insured, ".2f"),
            "annual_premium": format(policy.annual_premium, ".2f"),
            "status": policy.status,
            "start_date": policy.start_date,
            "end_date": policy.end_date,
            "city": city,
            "owner_name": owner_name
        }

    def get_policies(self, owner_id=None, status=None):
        policies = self.repository.get_policies(owner_id, status)

        result = []

        for policy in policies:
            result.append({
                "id": policy.id,
                "home_id": policy.home_id,
                "policy_number": policy.policy_number,
                "sum_insured": format(policy.sum_insured, ".2f"),
                "annual_premium": format(policy.annual_premium, ".2f"),
                "status": policy.status,
                "start_date": policy.start_date,
                "end_date": policy.end_date
            })

        return result

    def cancel_policy(self, policy_id):
        try:
            policy = self.repository.get_policy(policy_id)

            if not policy:
                raise LookupError("Policy not found")

            if policy.status == "CANCELLED":
                raise FileExistsError("Policy is already cancelled")

            policy.status = "CANCELLED"

            self.repository.update_policy(policy)
            self.session.commit()

            return policy

        except Exception:
            self.session.rollback()
            raise
