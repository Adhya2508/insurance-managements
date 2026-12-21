
from flask import jsonify, current_app
from flask_openapi3 import APIBlueprint
from pydantic import BaseModel, Field

from insurance.schemas.registration import OwnerCreate, HomeCreate
from insurance.services.registration_service import RegistrationService


registration_api = APIBlueprint(
    "registration",
    __name__,
    abp_tags=[]
)


class OwnerPath(BaseModel):
    owner_id: int = Field(..., description="Homeowner ID")


class HomesQuery(BaseModel):
    city: str | None = Field(
        None,
        description="Filter homes by city"
    )


def get_session():
    session_factory = current_app.config["SESSION_FACTORY"]
    return session_factory()


@registration_api.post(
    "/owners",
    summary="Create a homeowner",
    responses={
        201: {"description": "Homeowner created successfully"},
        409: {"description": "Email already registered"},
        422: {"description": "Invalid input"}
    }
)
def create_owner(body: OwnerCreate):
    session = get_session()

    try:
        owner = RegistrationService(session).register_owner(body)

        return jsonify({
            "id": owner.id,
            "name": owner.name,
            "email": owner.email
        }), 201

    except FileExistsError as e:
        return jsonify({"detail": str(e)}), 409

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@registration_api.post(
    "/owners/<int:owner_id>/homes",
    summary="Register a home for an owner",
    responses={
        201: {"description": "Home registered successfully"},
        404: {"description": "Homeowner not found"},
        422: {"description": "Invalid input"}
    }
)
def create_home(path: OwnerPath, body: HomeCreate):
    session = get_session()

    try:
        home = RegistrationService(session).register_home(
            path.owner_id,
            body
        )

        return jsonify({
            "id": home.id,
            "owner_id": home.owner_id,
            "address": home.address,
            "city": home.city,
            "rebuild_value": format(home.rebuild_value, ".2f")
        }), 201

    except LookupError as e:
        return jsonify({"detail": str(e)}), 404

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@registration_api.get(
    "/owners/<int:owner_id>",
    summary="Get homeowner details",
    responses={
        200: {"description": "Homeowner details retrieved"},
        404: {"description": "Homeowner not found"}
    }
)
def get_owner(path: OwnerPath):
    session = get_session()

    try:
        result = RegistrationService(session).get_owner_summary(
            path.owner_id
        )

        return jsonify(result), 200

    except LookupError as e:
        return jsonify({"detail": str(e)}), 404

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@registration_api.get(
    "/homes",
    summary="Get all homes",
    responses={
        200: {"description": "Homes retrieved successfully"}
    }
)
def get_homes(query: HomesQuery):
    session = get_session()

    try:
        city = query.city

        if city:
            city = city.strip()

        result = RegistrationService(session).get_homes(city)

        return jsonify(result), 200

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()
