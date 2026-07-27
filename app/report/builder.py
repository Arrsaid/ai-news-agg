from __future__ import annotations

from datetime import datetime, timedelta, timezone
from html import escape

from app.db.database import Session
from app.db.models import Item
from app.report.summarize import Newsletter, curate, summarize

ACCENT = "#D97757"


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
            body = f"<p>Aucun contenu depuis le {since:%d/%m/%Y %H:%M} UTC.</p>"
            return _document(datetime.now(timezone.utc), body)
        newsletter = curate(items)
        return render(items, newsletter)


def render(items: list[Item], newsletter: Newsletter) -> str:
    now = datetime.now(timezone.utc)
    picks = [p for p in newsletter.picks if 0 <= p.index < len(items)]
    picks.sort(key=lambda p: items[p.index].kind == "youtube")
    cards = [_card(items[p.index], p.angle) for p in picks]
    body = (
        f'<p style="font-size:16px;margin:0 0 8px">Bonjour Said,</p>'
        f'<p style="font-size:16px;line-height:1.6;color:#333;margin:0 0 24px">{escape(newsletter.intro)}</p>'
        + "".join(cards)
    )
    return _document(now, body)


def _card(item: Item, angle: str) -> str:
    return (
        '<div style="background:#fff;border-radius:10px;padding:20px;margin:0 0 16px;'
        'box-shadow:0 1px 3px rgba(0,0,0,0.08)">'
        f'<div style="font-size:12px;text-transform:uppercase;letter-spacing:0.5px;'
        f'color:{ACCENT};font-weight:700;margin:0 0 6px">{escape(item.source)}</div>'
        f'<h2 style="font-size:19px;line-height:1.3;margin:0 0 10px">'
        f'<a href="{escape(item.url)}" style="color:#111;text-decoration:none">{escape(item.title)}</a></h2>'
        f'<p style="font-size:15px;line-height:1.6;color:#444;margin:0 0 14px">{escape(angle)}</p>'
        f'<a href="{escape(item.url)}" style="font-size:14px;font-weight:600;'
        f'color:{ACCENT};text-decoration:none">En savoir plus →</a>'
        "</div>"
    )


def _document(now: datetime, body: str) -> str:
    return (
        '<div style="background:#f4f5f7;padding:24px 0;font-family:'
        '-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif">'
        '<div style="max-width:1000px;margin:0 auto;padding:0 16px">'
        f'<h1 style="font-size:24px;margin:0 0 20px;color:#111">📰 Rapport IA '
        f'<span style="font-weight:400;color:#888;font-size:18px">— {now:%d/%m/%Y}</span></h1>'
        f"{body}"
        '<p style="font-size:12px;color:#999;text-align:center;margin:24px 0 0">'
        "Généré automatiquement par ai-news-agg</p>"
        "</div></div>"
    )


if __name__ == "__main__":
    report = build_report(hours=24)
    print(report)
