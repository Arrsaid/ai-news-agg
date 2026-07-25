from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.db.store import save_items
from app.ingestion.sources import BLOGS, YOUTUBE_CHANNELS
from app.ingestion.youtube import YouTubeChannel


@dataclass
class Item:
    source: str
    kind: str
    external_id: str
    title: str
    url: str
    published_at: datetime
    text: str | None


def ingest(since: datetime) -> list[Item]:
    items: list[Item] = []
    items.extend(_ingest_youtube(since))
    items.extend(_ingest_blogs(since))
    return items


def _ingest_youtube(since: datetime) -> list[Item]:
    items: list[Item] = []
    for handle in YOUTUBE_CHANNELS:
        try:
            channel = YouTubeChannel(handle)
            for video in channel.fetch_videos(since):
                text = YouTubeChannel.fetch_transcript(video.video_id)
                items.append(
                    Item(
                        source=handle,
                        kind="youtube",
                        external_id=video.video_id,
                        title=video.title,
                        url=video.url,
                        published_at=video.published_at,
                        text=text,
                    )
                )
        except Exception as error:
            print(f"[!] YouTube {handle} ignoré : {error}")
    return items


def _ingest_blogs(since: datetime) -> list[Item]:
    items: list[Item] = []
    for blog in BLOGS:
        try:
            for article in blog.fetch_articles(since):
                items.append(
                    Item(
                        source=blog.name,
                        kind="blog",
                        external_id=article.url,
                        title=article.title,
                        url=article.url,
                        published_at=article.published_at,
                        text=article.text,
                    )
                )
        except Exception as error:
            print(f"[!] Blog {blog.name} ignoré : {error}")
    return items


if __name__ == "__main__":
    since = datetime.now(timezone.utc) - timedelta(days=3)
    items = ingest(since)
    for it in items:
        print(f"- [{it.kind}] [{it.published_at:%Y-%m-%d}] {it.source} — {it.title}")
    saved = save_items(items)
    print(f"\n{len(items)} item(s) récupéré(s), {saved} nouveau(x) enregistré(s)")


# Pour tester ce fichier, depuis la racine du projet :
#   uv run python -m app.ingestion.runner
# Sous Windows (PowerShell), pour bien afficher les accents :
#   $env:PYTHONIOENCODING="utf-8"; uv run python -m app.ingestion.runner
