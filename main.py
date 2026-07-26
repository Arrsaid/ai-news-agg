from datetime import datetime, timedelta, timezone

from app.db.database import init_db
from app.db.store import save_items
from app.ingestion.runner import ingest
from app.report.builder import build_report


def main(hours: int = 24):
    init_db()
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    items = ingest(since)
    saved = save_items(items)
    print(f"{len(items)} item(s) récupéré(s), {saved} nouveau(x) enregistré(s).")

    report = build_report(hours=hours)
    print("\n" + report)


if __name__ == "__main__":
    main(hours=24)  # Ingère et résume les dernières 24h
