import logging
from datetime import datetime

import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class WallstreetcnFetcher(BaseFetcher):
    """华尔街见闻 7x24 快讯 (Live API)"""

    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }
            resp = requests.get(
                Config.WALLSTREETCN_LIVE_API,
                params={"channel": "global-channel", "limit": Config.MAX_NEWS_PER_SOURCE},
                headers=headers,
                timeout=15,
                proxies=Config.proxies(),
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != 20000:
                logger.warning("[华尔街见闻] API 返回异常 code: %s", data.get("code"))
                return items

            for entry in data.get("data", {}).get("items", [])[: Config.MAX_NEWS_PER_SOURCE]:
                title = (entry.get("title") or "").strip()
                content_text = (entry.get("content_text") or "").strip()
                if not title and content_text:
                    title = content_text[:60]
                if not title:
                    continue

                pub = None
                display_time = entry.get("display_time")
                if display_time:
                    try:
                        pub = datetime.fromtimestamp(int(display_time))
                    except Exception:
                        pass

                items.append(NewsItem(
                    title=title,
                    url=entry.get("uri", ""),
                    source=Source.WALLSTREETCN,
                    summary=content_text[:200] if content_text else "",
                    published=pub,
                ))
            logger.info("[华尔街见闻] 获取 %d 条快讯", len(items))
        except Exception as e:
            logger.warning("[华尔街见闻] 抓取失败: %s", e)
        return items
