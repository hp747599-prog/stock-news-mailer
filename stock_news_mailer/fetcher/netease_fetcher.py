import json
import logging
import re
from datetime import datetime

import requests

from ..config import Config
from ..models import NewsItem, Source
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class NeteaseFetcher(BaseFetcher):
    """网易财经新闻 (JSONP 接口，返回 JavaScript 对象)"""

    def fetch(self) -> list[NewsItem]:
        items: list[NewsItem] = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://money.163.com/",
            }
            resp = requests.get(
                Config.NETEASE_FINANCE_JSON,
                headers=headers,
                timeout=15,
                proxies=Config.proxies(),
            )
            resp.raise_for_status()

            text = resp.text
            if text.startswith("var data="):
                text = text[9:]
            if text.endswith(";"):
                text = text[:-1]

            # JS 对象的属性名无引号 — 用正则补上双引号使其成为合法 JSON
            json_str = re.sub(r'(?<=[{,])\s*(\w+)\s*:', r'"\1":', text)
            data = json.loads(json_str)

            news_arrays = data.get("news", [])
            for group in news_arrays:
                for entry in group:
                    if len(items) >= Config.MAX_NEWS_PER_SOURCE:
                        break
                    title = (entry.get("t") or "").strip()
                    url = (entry.get("l") or "").strip()
                    if not title or not url:
                        continue

                    pub = None
                    pub_str = entry.get("p", "")
                    if pub_str:
                        try:
                            pub = datetime.strptime(pub_str, "%Y-%m-%d %H:%M:%S")
                        except Exception:
                            pass

                    items.append(NewsItem(
                        title=title,
                        url=url,
                        source=Source.NETEASE,
                        summary="",
                        published=pub,
                    ))
                if len(items) >= Config.MAX_NEWS_PER_SOURCE:
                    break

            logger.info("[网易财经] 获取 %d 条新闻", len(items))
        except Exception as e:
            logger.warning("[网易财经] 抓取失败: %s", e)
        return items
