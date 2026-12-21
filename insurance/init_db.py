
from insurance.config.database import engine
from insurance.models import Base, Homeowner, Home, Policy, Claim


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    init_db()
