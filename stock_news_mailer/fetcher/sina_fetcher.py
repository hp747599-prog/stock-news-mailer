import logging

from ..models import NewsItem
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class SinaFetcher(BaseFetcher):
    """新浪财经 — API 已废弃 (返回一年前旧数据)，停止使用"""

    def fetch(self) -> list[NewsItem]:
        logger.info("[新浪财经] API 已废弃，跳过")
        return []
