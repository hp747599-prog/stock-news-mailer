import logging
import sys
from datetime import date

from .config import Config
from .dedup import deduplicate
from .fetcher.cls_fetcher import ClsFetcher
from .fetcher.english_rss_fetcher import EnglishRSSFetcher
from .fetcher.netease_fetcher import NeteaseFetcher
from .fetcher.tonghuashun_fetcher import TonghuashunFetcher
from .fetcher.wallstreetcn_fetcher import WallstreetcnFetcher
from .format_mail import render_email
from .mailer import send_email
from .models import Lang, NewsItem
from .translator import translate_items

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("stock_news")


def main():
    logger.info("开始抓取股市新闻...")

    fetchers = [
        TonghuashunFetcher(),
        WallstreetcnFetcher(),
        NeteaseFetcher(),
        ClsFetcher(),
        EnglishRSSFetcher(),
    ]

    all_items: list[NewsItem] = []
    errors: list[str] = []

    for fetcher in fetchers:
        name = fetcher.__class__.__name__
        try:
            items = fetcher.fetch()
            all_items.extend(items)
        except Exception as e:
            msg = f"{name}: {e}"
            errors.append(msg)
            logger.exception(msg)

    if not all_items:
        logger.warning("所有新闻源均未返回结果")
        html = _fallback_html(errors)
        subject = f"Daily Stock Market News - {date.today().isoformat()} (No Data)"
        send_email(html, subject)
        return

    all_items = deduplicate(all_items)

    zh_news = [i for i in all_items if i.lang == Lang.ZH]
    en_news = [i for i in all_items if i.lang == Lang.EN]

    # 翻译英文新闻
    if en_news:
        logger.info("正在翻译英文新闻...")
        en_translated = translate_items(en_news)
    else:
        en_translated = []

    html = render_email(zh_news, en_translated, errors)
    subject = f"每日股市新闻 - {date.today().isoformat()}"
    ok = send_email(html, subject)

    if ok:
        logger.info("完成: 中文 %d 条, 英文(已翻译) %d 条, 发送至 %s", len(zh_news), len(en_translated), Config.RECIPIENT)
    else:
        logger.error("邮件发送失败")
        sys.exit(1)


def _fallback_html(errors: list[str]) -> str:
    err_text = "<br>".join(errors) if errors else "未知错误"
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head>
<body style="font-family:sans-serif;padding:20px;">
<h2>Daily Stock Market News - {date.today().isoformat()}</h2>
<p style="color:red;">今日未能获取到任何新闻。</p>
<p>错误信息:<br>{err_text}</p>
</body></html>"""


if __name__ == "__main__":
    main()
