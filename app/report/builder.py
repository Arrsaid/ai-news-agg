from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.db.database import Session
from app.db.models import Item
from app.report.summarize import summarize


def build_report(hours: int = 24) -> str:
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    with Session() as session:
        items = (
            session.query(Item)
            .filter(Item.published_at >= since)
            .order_by(Item.published_at.desc())
            .all()
        )
        for item in items:
            if item.summary:
                continue
            if item.text:
                item.summary = summarize(item.title, item.text)
            else:
                item.summary = "(pas de contenu disponible)"
        session.commit()
        return render(items, since)


def render(items: list[Item], since: datetime) -> str:
    now = datetime.now(timezone.utc)
    lines = [
        f"# Rapport IA — {now:%d/%m/%Y}",
        "",
        f"{len(items)} contenu(s) depuis le {since:%d/%m/%Y %H:%M} UTC",
        "",
    ]
    for i, item in enumerate(items, start=1):
        lines += [
            f"## {i}. [{item.source}] {item.title}",
            "",
            item.summary or "",
            "",
            f"🔗 {item.url}",
            "",
        ]
    return "\n".join(lines)


if __name__ == "__main__":
    report = build_report(hours=24 * 7)
    print(report)
