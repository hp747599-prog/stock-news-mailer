from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Lang(Enum):
    ZH = "zh"
    EN = "en"


class Source(Enum):
    TONGHUASHUN = ("同花顺", Lang.ZH)
    WALLSTREETCN = ("华尔街见闻", Lang.ZH)
    NETEASE = ("网易财经", Lang.ZH)
    CNBC = ("CNBC", Lang.EN)
    MARKETWATCH = ("MarketWatch", Lang.EN)
    YAHOO = ("Yahoo Finance", Lang.EN)

    def __init__(self, label: str, lang: Lang):
        self.label = label
        self.lang = lang


@dataclass
class NewsItem:
    title: str
    url: str
    source: Source
    summary: str = ""
    published: datetime | None = None

    @property
    def lang(self) -> Lang:
        return self.source.lang
