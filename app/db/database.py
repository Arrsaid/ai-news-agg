from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL
from app.db.models import Base

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)


def init_db() -> None:
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init_db()
    print("Tables créées :", ", ".join(Base.metadata.tables))


# Pré-requis : le conteneur PostgreSQL doit tourner et un .env doit exister.
#   docker compose -f docker/docker-compose.yml up -d
#   uv run python -m app.db.database
