from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.db.database import Session
from app.db.models import Item
from app.report.summarize import Newsletter, curate, summarize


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
        if not items:
            return f"# Rapport IA — {datetime.now(timezone.utc):%d/%m/%Y}\n\nAucun contenu depuis le {since:%d/%m/%Y %H:%M} UTC."
        newsletter = curate(items)
        return render(items, newsletter)


def render(items: list[Item], newsletter: Newsletter) -> str:
    now = datetime.now(timezone.utc)
    lines = [
        f"# Rapport IA — {now:%d/%m/%Y}",
        "",
        "Bonjour Said,",
        "",
        newsletter.intro,
        "",
    ]
    rank = 1
    for pick in newsletter.picks:
        if not 0 <= pick.index < len(items):
            continue
        item = items[pick.index]
        lines += [
            f"## {rank}. [{item.source}] {item.title}",
            "",
            pick.angle,
            "",
            f"🔗 {item.url}",
            "",
        ]
        rank += 1
    return "\n".join(lines)


if __name__ == "__main__":
    report = build_report(hours=24 * 7)
    print(report)
