import logging
from datetime import datetime

import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class SinaFetcher(BaseFetcher):
    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://finance.sina.com.cn/",
        }
        for name, lid in Config.SINA_LIDS.items():
            url = Config.SINA_FINANCE_API.format(lid=lid, num=Config.MAX_NEWS_PER_SOURCE)
            try:
                resp = requests.get(url, headers=headers, timeout=10, proxies=Config.proxies())
                resp.raise_for_status()
                data = resp.json()
                for article in data.get("result", {}).get("data", []):
                    pub = None
                    ctime = article.get("ctime")
                    if ctime:
                        try:
                            pub = datetime.fromtimestamp(int(ctime))
                        except Exception:
                            pass
                    items.append(NewsItem(
                        title=article.get("title", "").strip(),
                        url=article.get("url", ""),
                        source=Source.SINA,
                        summary=article.get("intro", "").strip(),
                        published=pub,
                    ))
                logger.info("[新浪财经/%s] 获取 %d 条新闻", name, len(items))
            except Exception as e:
                logger.warning("[新浪财经/%s] 抓取失败: %s", name, e)
        return items
