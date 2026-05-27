import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .models import NewsItem

logger = logging.getLogger(__name__)

TEMPLATE_DIR = Path(__file__).parent / "templates"
_env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)


def render_email(
    zh_news: list[NewsItem],
    en_news: list[NewsItem],
    errors: list[str],
) -> str:
    source_stats = _build_source_stats(zh_news + en_news)
    template = _env.get_template("email.html")
    return template.render(
        date=datetime.now().strftime("%Y-%m-%d"),
        zh_news=zh_news,
        en_news=en_news,
        total_count=len(zh_news) + len(en_news),
        source_stats=source_stats,
        errors=errors,
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )


def _build_source_stats(items: list[NewsItem]) -> str:
    counts: dict[str, int] = {}
    for item in items:
        label = item.source.label
        counts[label] = counts.get(label, 0) + 1
    return ", ".join(f"{k}({v})" for k, v in counts.items())
