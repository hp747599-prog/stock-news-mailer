import logging
from difflib import SequenceMatcher

from .config import Config
from .models import NewsItem

logger = logging.getLogger(__name__)


def deduplicate(items: list[NewsItem]) -> list[NewsItem]:
    seen_urls: set[str] = set()
    result: list[NewsItem] = []

    for item in items:
        if item.url in seen_urls:
            continue
        seen_urls.add(item.url)

        is_dup = False
        for existing in result:
            similarity = SequenceMatcher(None, item.title.lower(), existing.title.lower()).ratio()
            if similarity >= Config.DEDUP_SIMILARITY_THRESHOLD:
                is_dup = True
                break

        if not is_dup:
            result.append(item)

    removed = len(items) - len(result)
    if removed:
        logger.info("去重移除 %d 条重复新闻，保留 %d 条", removed, len(result))
    return result
