import logging
from datetime import datetime
from email.utils import parsedate_to_datetime

import feedparser
import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class WallstreetcnFetcher(BaseFetcher):
    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }
            resp = requests.get(
                Config.WALLSTREETCN_RSS,
                headers=headers,
                timeout=15,
                proxies=Config.proxies(),
            )
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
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
                    source=Source.WALLSTREETCN,
                    summary=entry.get("summary", "").strip(),
                    published=pub,
                ))
            logger.info("[华尔街见闻] 获取 %d 条新闻", len(items))
        except Exception as e:
            logger.warning("[华尔街见闻] 抓取失败: %s", e)
        return items
