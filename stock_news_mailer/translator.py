import logging
import time

from deep_translator import GoogleTranslator

from .models import NewsItem

logger = logging.getLogger(__name__)

_translator = GoogleTranslator(source="en", target="zh-CN")
_SEPARATOR = " <SEP> "
_BATCH_SIZE = 8


def translate_items(items: list[NewsItem]) -> list[NewsItem]:
    """将英文新闻标题翻译为中文，返回翻译后的新列表"""
    if not items:
        return []

    titles = [item.title for item in items]
    translated_titles = []

    for i in range(0, len(titles), _BATCH_SIZE):
        batch = titles[i : i + _BATCH_SIZE]
        try:
            combined = _SEPARATOR.join(batch)
            translated_text = _translator.translate(combined)
            parts = translated_text.split(_SEPARATOR)
            # 如果分段数量不对，退回逐条翻译
            if len(parts) != len(batch):
                logger.warning("批量翻译分段不匹配 (期望%d, 实际%d)，逐条翻译", len(batch), len(parts))
                parts = _translate_one(batch)
            translated_titles.extend(parts)
        except Exception as e:
            logger.warning("批量翻译失败: %s，逐条重试", e)
            translated_titles.extend(_translate_one(batch))

    result = []
    for item, zh_title in zip(items, translated_titles):
        zh_title = zh_title.strip()
        if not zh_title or zh_title == item.title:
            zh_title = item.title
        result.append(NewsItem(
            title=zh_title,
            url=item.url,
            source=item.source,
            summary=item.summary,
            published=item.published,
        ))
    return result


def _translate_one(titles: list[str]) -> list[str]:
    results = []
    for title in titles:
        try:
            results.append(_translator.translate(title))
            time.sleep(0.2)
        except Exception as e:
            logger.warning("单条翻译失败: %s", e)
            results.append(title)
    return results
