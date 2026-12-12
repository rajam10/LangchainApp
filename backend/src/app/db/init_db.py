
from app.db.database import engine
from app.db.base import Base

# Import models so SQLAlchemy registers their tables.
from app.models import User, Conversation, Message


def create_tables():

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully.")


if __name__ == "__main__":
    create_tables()
