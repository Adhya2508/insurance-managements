
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import ValidationError
from sqlalchemy.orm import Session

from insurance.config.database import SessionLocal
from insurance.schemas.policy import PolicyCreate
from insurance.services.policy_service import PolicyService


policy_router = APIRouter()


def get_db():
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()


@policy_router.post("/homes/{home_id}/policies", status_code=201)
def create_policy(
    home_id: int,
    data: dict,
    session: Session = Depends(get_db)
):
    try:
        policy_data = PolicyCreate.model_validate(data)

        policy = PolicyService(session).issue_policy(
            home_id, policy_data
        )

        return {
            "id": policy.id,
            "home_id": policy.home_id,
            "policy_number": policy.policy_number,
            "sum_insured": format(policy.sum_insured, ".2f"),
            "annual_premium": format(policy.annual_premium, ".2f"),
            "status": policy.status
        }

    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors(include_context=False)
        )

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@policy_router.get("/policies/{policy_id}")
def get_policy(
    policy_id: int,
    session: Session = Depends(get_db)
):
    try:
        return PolicyService(session).get_policy(policy_id)

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


@policy_router.get("/policies")
def get_policies(
    owner_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    session: Session = Depends(get_db)
):
    if status is not None:
        status = status.strip().upper()

        if status not in ["ACTIVE", "CANCELLED"]:
            raise HTTPException(
                status_code=422,
                detail="Status must be ACTIVE or CANCELLED"
            )

    return PolicyService(session).get_policies(owner_id, status)


@policy_router.patch("/policies/{policy_id}/cancel")
def cancel_policy(
    policy_id: int,
    session: Session = Depends(get_db)
):
    try:
        PolicyService(session).cancel_policy(policy_id)
        return {"message": "Policy cancelled successfully"}

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
