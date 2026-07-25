from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

import feedparser
import trafilatura

BROWSER_HEADERS = {"User-Agent": "Mozilla/5.0"}
ANTHROPIC_BASE = "https://www.anthropic.com"
ANTHROPIC_LISTING = "https://www.anthropic.com/news"
ANTHROPIC_LINK_RE = re.compile(r"/news/[a-z0-9-]+")


@dataclass
class Article:
    title: str
    url: str
    published_at: datetime
    text: str | None = None


def extract_article(url: str) -> tuple[str | None, str | None, datetime | None]:
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        return None, None, None
    data = trafilatura.extract(downloaded, output_format="json", with_metadata=True)
    if not data:
        return None, None, None
    obj = json.loads(data)
    published_at = None
    if obj.get("date"):
        published_at = datetime.strptime(obj["date"], "%Y-%m-%d").replace(
            tzinfo=timezone.utc
        )
    return obj.get("title"), obj.get("text"), published_at


class RSSBlog:
    def __init__(self, name: str, feed_url: str):
        self.name = name
        self.feed_url = feed_url

    def fetch_articles(self, since: datetime) -> list[Article]:
        feed = feedparser.parse(self.feed_url)
        articles: list[Article] = []
        for entry in feed.entries:
            published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            if published_at < since:
                continue
            _, text, _ = extract_article(entry.link)
            articles.append(Article(entry.title, entry.link, published_at, text))
        return articles


class AnthropicBlog:
    name = "Anthropic"

    def fetch_articles(self, since: datetime) -> list[Article]:
        request = Request(ANTHROPIC_LISTING, headers=BROWSER_HEADERS)
        with urlopen(request) as response:
            html = response.read().decode("utf-8", errors="ignore")

        articles: list[Article] = []
        for path in sorted(set(ANTHROPIC_LINK_RE.findall(html))):
            url = ANTHROPIC_BASE + path
            title, text, published_at = extract_article(url)
            if published_at is None or published_at < since:
                continue
            articles.append(Article(title, url, published_at, text))
        return articles


if __name__ == "__main__":
    since = datetime.now(timezone.utc) - timedelta(days=2)
    blogs = [
        RSSBlog("OpenAI", "https://openai.com/news/rss.xml"),
        AnthropicBlog(),
    ]
    for blog in blogs:
        articles = blog.fetch_articles(since)
        print(
            f"\n=== {blog.name} : {len(articles)} article(s) depuis le {since:%Y-%m-%d} ==="
        )
        for a in articles:
            print(f"- [{a.published_at:%Y-%m-%d}] {a.title}")
            print(f"  {a.url}")
            print(f"  texte: {len(a.text or '')} caractères")


# Pour tester ce fichier, depuis la racine du projet :
#   uv run python -m app.ingestion.blog
