from datetime import datetime, timedelta, timezone

from app.db.database import init_db
from app.db.store import save_items
from app.ingestion.runner import ingest


def main(days: int = 3):
    init_db()
    since = datetime.now(timezone.utc) - timedelta(days=days)
    items = ingest(since)
    saved = save_items(items)
    print(f"{len(items)} item(s) récupéré(s), {saved} nouveau(x) enregistré(s).")


if __name__ == "__main__":
    main(days=1)  # Récupère les articles des dernières 24h
