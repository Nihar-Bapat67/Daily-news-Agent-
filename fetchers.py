"""Fetch stories from RSS feeds, Reddit, and Hacker News into a common shape."""

import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import feedparser
import requests

import config

# Browser-like UA: Reddit and some magazine feeds 403 script user-agents.
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/126.0 Safari/537.36 ai-news-digest/1.0")
HEADERS = {"User-Agent": USER_AGENT}


@dataclass
class Story:
    title: str
    url: str
    source: str
    published: datetime          # timezone-aware UTC
    summary: str = ""
    engagement: int = 0          # upvotes / HN points / 0 for RSS
    source_weight: float = 1.0
    topics: dict = field(default_factory=dict)  # topic -> keyword score

    @property
    def age_hours(self) -> float:
        return (datetime.now(timezone.utc) - self.published).total_seconds() / 3600


def _cutoff() -> datetime:
    return datetime.now(timezone.utc) - timedelta(hours=config.MAX_AGE_HOURS)


def _parse_entry_time(entry) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        t = getattr(entry, attr, None)
        if t:
            return datetime.fromtimestamp(time.mktime(t), tz=timezone.utc)
    return None


def _strip_html(text: str) -> str:
    import re
    return re.sub(r"<[^>]+>", " ", text or "").strip()


def fetch_rss(source: dict) -> list[Story]:
    resp = requests.get(source["url"], headers=HEADERS, timeout=20)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)
    stories = []
    for entry in feed.entries[:40]:
        published = _parse_entry_time(entry)
        if not published or published < _cutoff():
            continue
        summary = _strip_html(getattr(entry, "summary", ""))[:500]
        stories.append(Story(
            title=entry.get("title", "").strip(),
            url=entry.get("link", ""),
            source=source["name"],
            published=published,
            summary=summary,
            source_weight=source["weight"],
        ))
    return stories


def fetch_hn(source: dict) -> list[Story]:
    """Front page stories + recent AI-keyword stories from Algolia HN API."""
    since = int(_cutoff().timestamp())
    urls = [
        "https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=30",
        ("https://hn.algolia.com/api/v1/search_by_date?query=AI&tags=story"
         f"&numericFilters=created_at_i>{since},points>40&hitsPerPage=30"),
    ]
    seen, stories = set(), []
    for url in urls:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        for hit in resp.json()["hits"]:
            if hit["objectID"] in seen or not hit.get("title"):
                continue
            seen.add(hit["objectID"])
            published = datetime.fromtimestamp(hit["created_at_i"], tz=timezone.utc)
            if published < _cutoff():
                continue
            link = hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}"
            stories.append(Story(
                title=hit["title"].strip(),
                url=link,
                source=source["name"],
                published=published,
                engagement=hit.get("points", 0),
                source_weight=source["weight"],
            ))
    return stories


FETCHERS = {"rss": fetch_rss, "hn": fetch_hn}


def fetch_all() -> list[Story]:
    """Fetch every configured source; a failing source is logged, not fatal."""
    stories = []
    for source in config.SOURCES:
        try:
            batch = FETCHERS[source["kind"]](source)
            print(f"  [ok]   {source['name']}: {len(batch)} stories")
            stories.extend(batch)
        except Exception as exc:
            print(f"  [fail] {source['name']}: {exc}")
    return stories
