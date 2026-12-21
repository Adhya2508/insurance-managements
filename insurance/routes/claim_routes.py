
from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from insurance.routes.policy_routes import get_db
from insurance.schemas.claim import ClaimCreate, ClaimStatusUpdate
from insurance.services.claim_service import ClaimService


claim_router = APIRouter()


def claim_to_dict(claim):
    return {
        "claim_id": claim.claim_id,
        "policy_id": claim.policy_id,
        "claim_date": claim.claim_date,
        "claim_type": claim.claim_type,
        "claim_amount": format(claim.claim_amount, ".2f"),
        "description": claim.description,
        "status": claim.status
    }


@claim_router.post("/claims", status_code=201)
def create_claim(
    data: dict,
    session: Session = Depends(get_db)
):
    try:
        claim_data = ClaimCreate.model_validate(data)

        claim = ClaimService(session).create_claim(claim_data)

        return claim_to_dict(claim)

    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors(include_context=False)
        )

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@claim_router.get("/claims")
def get_claims(session: Session = Depends(get_db)):
    claims = ClaimService(session).get_claims()

    return [claim_to_dict(claim) for claim in claims]


@claim_router.get("/claims/{claim_id}")
def get_claim(
    claim_id: int,
    session: Session = Depends(get_db)
):
    try:
        claim = ClaimService(session).get_claim(claim_id)
        return claim_to_dict(claim)

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


@claim_router.get("/policies/{policy_id}/claims")
def get_policy_claims(
    policy_id: int,
    session: Session = Depends(get_db)
):
    try:
        claims = ClaimService(session).get_claims_by_policy(policy_id)

        return [claim_to_dict(claim) for claim in claims]

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


@claim_router.patch("/claims/{claim_id}/status")
def update_claim_status(
    claim_id: int,
    data: dict,
    session: Session = Depends(get_db)
):
    try:
        status_data = ClaimStatusUpdate.model_validate(data)

        claim = ClaimService(session).update_claim_status(
            claim_id,
            status_data.status
        )

        return claim_to_dict(claim)

    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors(include_context=False)
        )

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
