
from flask import jsonify, current_app
from flask_openapi3 import APIBlueprint
from pydantic import BaseModel, Field

from insurance.schemas.claim import ClaimCreate, ClaimStatusUpdate
from insurance.services.claim_service import ClaimService


claim_api = APIBlueprint(
    "claims",
    __name__,
    abp_tags=[]
)


class ClaimPath(BaseModel):
    claim_id: int = Field(..., description="Claim ID")


class PolicyPath(BaseModel):
    policy_id: int = Field(..., description="Policy ID")


def get_session():
    session_factory = current_app.config["SESSION_FACTORY"]
    return session_factory()


def claim_to_dict(claim):
    return {
        "claim_id": claim.claim_id,
        "policy_id": claim.policy_id,
        "claim_date": claim.claim_date.isoformat(),
        "claim_type": claim.claim_type,
        "claim_amount": format(claim.claim_amount, ".2f"),
        "description": claim.description,
        "status": claim.status
    }


@claim_api.post(
    "/claims",
    summary="Create a claim",
    responses={
        201: {"description": "Claim created successfully"},
        404: {"description": "Policy not found"},
        422: {"description": "Invalid claim"}
    }
)
def create_claim(body: ClaimCreate):
    session = get_session()

    try:
        claim = ClaimService(session).create_claim(body)

        return jsonify(claim_to_dict(claim)), 201

    except LookupError as e:
        return jsonify({"detail": str(e)}), 404

    except ValueError as e:
        return jsonify({"detail": str(e)}), 422

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@claim_api.get(
    "/claims",
    summary="Get all claims",
    responses={
        200: {"description": "Claims retrieved successfully"}
    }
)
def get_claims():
    session = get_session()

    try:
        claims = ClaimService(session).get_claims()

        return jsonify([
            claim_to_dict(claim) for claim in claims
        ]), 200

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@claim_api.get(
    "/claims/<int:claim_id>",
    summary="Get claim by ID",
    responses={
        200: {"description": "Claim retrieved successfully"},
        404: {"description": "Claim not found"}
    }
)
def get_claim(path: ClaimPath):
    session = get_session()

    try:
        claim = ClaimService(session).get_claim(path.claim_id)

        return jsonify(claim_to_dict(claim)), 200

    except LookupError as e:
        return jsonify({"detail": str(e)}), 404

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@claim_api.get(
    "/policies/<int:policy_id>/claims",
    summary="Get claims for a policy",
    responses={
        200: {"description": "Policy claims retrieved"},
        404: {"description": "Policy not found"}
    }
)
def get_policy_claims(path: PolicyPath):
    session = get_session()

    try:
        claims = ClaimService(session).get_claims_by_policy(
            path.policy_id
        )

        return jsonify([
            claim_to_dict(claim) for claim in claims
        ]), 200

    except LookupError as e:
        return jsonify({"detail": str(e)}), 404

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()


@claim_api.patch(
    "/claims/<int:claim_id>/status",
    summary="Approve or reject a claim",
    responses={
        200: {"description": "Claim status updated"},
        404: {"description": "Claim not found"},
        409: {"description": "Claim cannot be updated"},
        422: {"description": "Invalid status"}
    }
)
def update_claim_status(
    path: ClaimPath,
    body: ClaimStatusUpdate
):
    session = get_session()

    try:
        claim = ClaimService(session).update_claim_status(
            path.claim_id,
            body.status
        )

        return jsonify(claim_to_dict(claim)), 200

    except LookupError as e:
        return jsonify({"detail": str(e)}), 404

    except ValueError as e:
        return jsonify({"detail": str(e)}), 409

    except Exception:
        return jsonify({"detail": "Internal server error"}), 500

    finally:
        session.close()
