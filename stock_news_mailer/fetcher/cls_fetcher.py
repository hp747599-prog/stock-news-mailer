import logging

from ..models import NewsItem
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class ClsFetcher(BaseFetcher):
    """财联社电报 — API 已失效 (2026-05)，暂时返回空列表"""

    def fetch(self) -> list[NewsItem]:
        logger.info("[财联社] API 已失效，跳过")
        return []
