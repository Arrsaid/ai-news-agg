from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL
from app.db.models import Base

# Render fournit une URL "postgresql://" ; psycopg3 attend "postgresql+psycopg://".
url = DATABASE_URL
if url and url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(url)
Session = sessionmaker(bind=engine)


def init_db() -> None:
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init_db()
    print("Tables créées :", ", ".join(Base.metadata.tables))


# Pré-requis : le conteneur PostgreSQL doit tourner et un .env doit exister.
#   docker compose -f docker/docker-compose.yml up -d
#   uv run python -m app.db.database
