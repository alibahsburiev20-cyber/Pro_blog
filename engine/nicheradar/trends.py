"""Google Trends via pytrends (free, no key).

Used for the "gap" side of the product: topics people search for a lot
but nobody covers well on YouTube yet.
"""

from __future__ import annotations

import logging
from typing import Optional

from pytrends.request import TrendReq

log = logging.getLogger(__name__)


class TrendsClient:
    def __init__(self, hl: str = "en-US", tz: int = 0):
        self._pytrends = TrendReq(hl=hl, tz=tz, timeout=(10, 15))

    def interest(self, keywords: list[str], geo: str = "US", timeframe: str = "today 3-m") -> dict[str, float]:
        """Average 0..100 interest per keyword over the timeframe."""
        keywords = [k for k in keywords if k][:5]  # pytrends limit
        if not keywords:
            return {}
        try:
            self._pytrends.build_payload(keywords, timeframe=timeframe, geo=geo)
            df = self._pytrends.interest_over_time()
            if df.empty:
                return {}
            df = df.drop(columns=["isPartial"], errors="ignore")
            return {kw: float(df[kw].mean()) for kw in keywords if kw in df.columns}
        except Exception as exc:  # noqa: BLE001 - trends are optional enrichment
            log.warning("trends interest failed: %s", exc)
            return {}

    def related_queries(self, keyword: str, geo: str = "US") -> list[str]:
        """Rising related queries — candidate gap topics."""
        try:
            self._pytrends.build_payload([keyword], timeframe="today 3-m", geo=geo)
            related = self._pytrends.related_queries()
            frame = related.get(keyword, {}).get("rising")
            if frame is None or frame.empty:
                return []
            return [str(q) for q in frame["query"].head(10).tolist()]
        except Exception as exc:  # noqa: BLE001
            log.warning("trends related queries failed: %s", exc)
            return []

    def autocomplete(self, keyword: str) -> list[str]:
        """YouTube/Google autocomplete suggestions — free demand signal."""
        try:
            out: list[str] = []
            for suggestion in self._pytrends.suggestions(keyword)[:10]:
                if isinstance(suggestion, dict):
                    out.append(str(suggestion.get("title") or suggestion.get("query") or ""))
                else:
                    out.append(str(suggestion))
            return [s for s in out if s]
        except Exception as exc:  # noqa: BLE001
            log.warning("trends suggestions failed: %s", exc)
            return []
