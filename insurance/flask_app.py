
from flask_openapi3 import OpenAPI, Info

from insurance.config.database import SessionLocal
from insurance.routes.registration_routes import registration_api
from insurance.routes.claim_flask_routes import claim_api


info = Info(
    title="Home Insurance API",
    version="1.0.0",
    description="API for homeowner, home registration and claims management"
)


def create_app(session_factory=None):
    app = OpenAPI(__name__, info=info)

    if session_factory is None:
        session_factory = SessionLocal

    app.config["SESSION_FACTORY"] = session_factory

    app.register_api(registration_api)
    app.register_api(claim_api)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
