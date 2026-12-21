
from decimal import Decimal

from insurance.models import Home
from insurance.repositories.registration_repository import RegistrationRepository


class RegistrationService:

    def __init__(self, session):
        self.session = session
        self.repository = RegistrationRepository(session)

    def register_owner(self, data):
        try:
            existing = self.repository.get_owner_by_email(data.email)

            if existing:
                raise FileExistsError("Email already registered")

            from insurance.models import Homeowner

            owner = Homeowner(
                name=data.name,
                email=data.email
            )

            self.repository.create_owner(owner)
            self.session.commit()

            return owner

        except Exception:
            self.session.rollback()
            raise

    def register_home(self, owner_id, data):
        try:
            owner = self.repository.get_owner(owner_id)

            if not owner:
                raise LookupError("Homeowner not found")

            home = Home(
                owner_id=owner_id,
                address=data.address,
                city=data.city,
                rebuild_value=Decimal(str(data.rebuild_value))
            )

            self.repository.create_home(home)
            self.session.commit()

            return home

        except Exception:
            self.session.rollback()
            raise

    def get_owner_summary(self, owner_id):
        owner = self.repository.get_owner(owner_id)

        if not owner:
            raise LookupError("Homeowner not found")

        homes = self.repository.get_owner_homes(owner_id)

        home_list = []

        for home in homes:
            active_policy = self.repository.get_active_policy_number(home.id)

            home_list.append({
                "id": home.id,
                "owner_id": home.owner_id,
                "address": home.address,
                "city": home.city,
                "rebuild_value": format(home.rebuild_value, ".2f"),
                "active_policy_number": active_policy
            })

        return {
            "id": owner.id,
            "name": owner.name,
            "email": owner.email,
            "homes": home_list
        }

    def get_homes(self, city=None):
        homes = self.repository.get_homes(city)

        result = []

        for home in homes:
            result.append({
                "id": home.id,
                "owner_id": home.owner_id,
                "address": home.address,
                "city": home.city,
                "rebuild_value": format(home.rebuild_value, ".2f")
            })

        return result
