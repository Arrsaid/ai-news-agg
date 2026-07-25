from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

import feedparser
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled

RSS_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
TRANSCRIPT_LANGUAGES = ["fr", "en"]
BROWSER_HEADERS = {"User-Agent": "Mozilla/5.0"}
CHANNEL_ID_RE = re.compile(r"UC[\w-]{22}")
EXTERNAL_ID_RE = re.compile(r'"(?:externalId|channelId)":"(UC[\w-]{22})"')


@dataclass
class Video:
    video_id: str
    title: str
    url: str
    published_at: datetime
    transcript: str | None = None


class YouTubeChannel:
    def __init__(self, handle_or_url: str):
        self.channel_id = self._resolve_channel_id(handle_or_url)

    @staticmethod
    def _resolve_channel_id(handle_or_url: str) -> str:
        value = handle_or_url.strip()
        if CHANNEL_ID_RE.fullmatch(value):
            return value

        if value.startswith("http"):
            url = value
        else:
            handle = value if value.startswith("@") else f"@{value}"
            url = f"https://www.youtube.com/{handle}"

        request = Request(url, headers=BROWSER_HEADERS)
        with urlopen(request) as response:
            html = response.read().decode("utf-8", errors="ignore")

        match = EXTERNAL_ID_RE.search(html)
        if not match:
            raise ValueError(f"channel_id introuvable pour : {handle_or_url}")
        return match.group(1)

    def fetch_videos(self, since: datetime) -> list[Video]:
        feed = feedparser.parse(RSS_URL.format(channel_id=self.channel_id))
        videos: list[Video] = []
        for entry in feed.entries:
            published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            if published_at < since:
                continue
            videos.append(
                Video(
                    video_id=entry.yt_videoid,
                    title=entry.title,
                    url=entry.link,
                    published_at=published_at,
                )
            )
        return videos

    @staticmethod
    def fetch_transcript(video_id: str) -> str | None:
        api = YouTubeTranscriptApi()
        try:
            fetched = api.fetch(video_id, languages=TRANSCRIPT_LANGUAGES)
        except TranscriptsDisabled, NoTranscriptFound:
            return None
        return " ".join(snippet.text for snippet in fetched)


if __name__ == "__main__":
    # Pour tester ce fichier, depuis la racine du projet :
    # uv run python -m app.ingestion.youtube
    channel = YouTubeChannel("@daveebbelaar")
    print(f"channel_id -> {channel.channel_id}\n")

    since = datetime.now(timezone.utc) - timedelta(days=30)
    videos = channel.fetch_videos(since)
    print(f"{len(videos)} vidéo(s) depuis le {since:%Y-%m-%d}\n")
    for v in videos:
        print(f"- [{v.published_at:%Y-%m-%d}] {v.title}")
        print(f"  {v.url}")

    if videos:
        print("\nTranscript de la vidéo la plus récente :")
        text = channel.fetch_transcript(videos[0].video_id)
        print((text[:300] + " ...") if text else "  (pas de transcript disponible)")
