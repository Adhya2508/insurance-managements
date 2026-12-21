
from fastapi import FastAPI

from insurance.routes.policy_routes import policy_router
from insurance.routes.claim_routes import claim_router


def create_app():
    app = FastAPI(title="Home Insurance API")

    app.include_router(policy_router)
    app.include_router(claim_router)

    return app


app = create_app()
