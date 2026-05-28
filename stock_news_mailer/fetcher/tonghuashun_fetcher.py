import logging
from datetime import datetime

import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class TonghuashunFetcher(BaseFetcher):
    """同花顺财经新闻 (7x24 推送 API)"""

    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }
            resp = requests.get(
                Config.TONGHUASHUN_API,
                headers=headers,
                timeout=15,
                proxies=Config.proxies(),
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != "200":
                logger.warning("[同花顺] API 返回异常 code: %s", data.get("code"))
                return items

            for entry in data.get("data", {}).get("list", [])[: Config.MAX_NEWS_PER_SOURCE]:
                title = (entry.get("title") or "").strip()
                if not title:
                    continue

                pub = None
                ctime = entry.get("ctime")
                if ctime:
                    try:
                        ts = int(ctime)
                        if ts > 10000000000:  # 毫秒级时间戳
                            ts = ts // 1000
                        pub = datetime.fromtimestamp(ts)
                    except Exception:
                        pass

                items.append(NewsItem(
                    title=title,
                    url=entry.get("url", ""),
                    source=Source.TONGHUASHUN,
                    summary=(entry.get("digest") or "").strip(),
                    published=pub,
                ))
            logger.info("[同花顺] 获取 %d 条新闻", len(items))
        except Exception as e:
            logger.warning("[同花顺] 抓取失败: %s", e)
        return items
