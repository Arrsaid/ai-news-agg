from datetime import datetime, timedelta, timezone

from app.db.database import init_db
from app.db.store import save_items
from app.delivery.email import send_email
from app.ingestion.runner import ingest
from app.report.builder import build_report


def main(hours: int = 24):
    init_db()
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    items = ingest(since)
    saved = save_items(items)
    print(f"{len(items)} item(s) récupéré(s), {saved} nouveau(x) enregistré(s).")

    report = build_report(hours=hours)
    subject = f"Rapport IA — {datetime.now(timezone.utc):%d/%m/%Y}"
    send_email(subject, report)
    print("Rapport envoyé par email.")


if __name__ == "__main__":
    main(hours=24 * 7)  # Ingère et résume les dernières 24h
