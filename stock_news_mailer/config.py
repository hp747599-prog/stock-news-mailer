import os
import sys
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    val = os.environ.get(key, "")
    if not val:
        print(f"[ERROR] 缺少必要的环境变量: {key}")
        print("请在 .env 文件中配置，参考 .env.example")
        sys.exit(1)
    return val


class Config:
    GMAIL_USER = _require("GMAIL_USER")
    GMAIL_APP_PASS = _require("GMAIL_APP_PASS")
    RECIPIENT = _require("RECIPIENT")

    PROXY_HTTP = os.environ.get("PROXY_HTTP", "")
    PROXY_HTTPS = os.environ.get("PROXY_HTTPS", "")

    MAX_NEWS_PER_SOURCE = 15
    DEDUP_SIMILARITY_THRESHOLD = 0.70

    SINA_FINANCE_API = (
        "https://feed.mix.sina.com.cn/api/roll/get"
        "?pageid=153&lid={lid}&k=&num={num}&page=1"
    )
    SINA_LIDS = {
        "domestic": 2510,
        "us_stock": 2512,
        "a_stock": 2513,
        "hk_stock": 2515,
    }

    WALLSTREETCN_LIVE_API = "https://api-one.wallstcn.com/apiv1/content/lives"
    NETEASE_FINANCE_JSON = "http://money.163.com/special/00251G8F/news_json.js"
    # CLS 电报 API 已失效 (2026-05)，暂不可用
    # CLS_TELEGRAPH = "https://www.cls.cn/api/telegraph/list"

    RSS_FEEDS = {
        "CNBC Top News": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
        "CNBC Finance": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000564",
        "CNBC Economy": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10001147",
        "CNBC Tech": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000415",
        "MarketWatch": "https://feeds.marketwatch.com/marketwatch/topstories/",
        "Yahoo Finance": "https://finance.yahoo.com/news/rssindex",
    }

    @classmethod
    def proxies(cls) -> dict[str, str] | None:
        p = {}
        if cls.PROXY_HTTP:
            p["http"] = cls.PROXY_HTTP
        if cls.PROXY_HTTPS:
            p["https"] = cls.PROXY_HTTPS
        return p or None
