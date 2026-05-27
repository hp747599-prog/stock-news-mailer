import logging
from datetime import datetime

import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class ClsFetcher(BaseFetcher):
    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Content-Type": "application/json",
                "Referer": "https://www.cls.cn/telegraph",
            }
            resp = requests.post(
                Config.CLS_TELEGRAPH,
                json={"category": "all", "page": 1, "rn": Config.MAX_NEWS_PER_SOURCE},
                headers=headers,
                timeout=10,
                proxies=Config.proxies(),
            )
            resp.raise_for_status()
            data = resp.json()
            for item in data.get("data", {}).get("roll_data", []):
                pub = None
                ctime = item.get("ctime")
                if ctime:
                    try:
                        pub = datetime.fromtimestamp(int(ctime))
                    except Exception:
                        pass
                items.append(NewsItem(
                    title=item.get("title", "").strip(),
                    url=f"https://www.cls.cn/detail/{item.get('id', '')}",
                    source=Source.CLS,
                    summary=item.get("brief", "").strip(),
                    published=pub,
                ))
            logger.info("[财联社] 获取 %d 条新闻", len(items))
        except Exception as e:
            logger.warning("[财联社] 抓取失败: %s", e)
        return items
