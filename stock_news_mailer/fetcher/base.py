import logging
from abc import ABC, abstractmethod

from ..models import NewsItem

logger = logging.getLogger(__name__)


class BaseFetcher(ABC):
    @abstractmethod
    def fetch(self) -> list[NewsItem]:
        ...
