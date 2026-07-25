from __future__ import annotations

from app.db.database import Session
from app.db.models import Item


def save_items(items) -> int:
    saved = 0
    with Session() as session:
        for item in items:
            already = (
                session.query(Item)
                .filter_by(external_id=item.external_id)
                .first()
            )
            if already:
                continue
            session.add(
                Item(
                    source=item.source,
                    kind=item.kind,
                    external_id=item.external_id,
                    title=item.title,
                    url=item.url,
                    published_at=item.published_at,
                    text=item.text,
                )
            )
            saved += 1
        session.commit()
    return saved
