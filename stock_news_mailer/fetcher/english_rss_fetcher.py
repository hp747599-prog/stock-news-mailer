import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from email.utils import parsedate_to_datetime

import feedparser
import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class EnglishRSSFetcher(BaseFetcher):
    SOURCE_MAP = {
        "CNBC Top News": Source.CNBC,
        "CNBC Finance": Source.CNBC,
        "CNBC Economy": Source.CNBC,
        "CNBC Tech": Source.CNBC,
        "MarketWatch": Source.MARKETWATCH,
        "Yahoo Finance": Source.YAHOO,
    }

    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = {
                pool.submit(self._fetch_one, name, url): name
                for name, url in Config.RSS_FEEDS.items()
            }
            for future in as_completed(futures):
                name = futures[future]
                try:
                    result = future.result()
                    items.extend(result)
                    logger.info(f"[{name}] 获取 %d 条新闻", len(result))
                except Exception as e:
                    logger.warning("[%s] 抓取失败: %s", name, e)
        return items

    def _fetch_one(self, name: str, url: str) -> list[NewsItem]:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=15, proxies=Config.proxies())
        resp.raise_for_status()

        feed = feedparser.parse(resp.content)
        items = []
        source = self.SOURCE_MAP[name]
        for entry in feed.entries[: Config.MAX_NEWS_PER_SOURCE]:
            pub = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                try:
                    pub = parsedate_to_datetime(entry.published)
                except Exception:
                    pass
            items.append(NewsItem(
                title=entry.get("title", "").strip(),
                url=entry.get("link", ""),
                source=source,
                summary=entry.get("summary", "").strip(),
                published=pub,
            ))
        return items
