"""Pain-point mining from YouTube comments.

People literally ask for videos in comments: "how do I...", "why does
nobody cover...", "please make a video about...". Those are free,
high-intent gap signals that paid tools rarely surface well.
"""

from __future__ import annotations

import re

# EN + RU patterns for requests / complaints / missing content.
PAIN_PATTERNS = [
    r"\bhow (do|can|to)\b",
    r"\bhow (to|do i|can i)\b",
    r"\bwhy (is|are|does|do) (nobody|no one|there no)\b",
    r"\bno one (talks|mentions|makes|covers)\b",
    r"\bnobody (talks|mentions|makes|covers)\b",
    r"\bplease (make|do|cover|create)\b",
    r"\bany (good|better|free|alternative|recommendation)\b",
    r"\blooking for\b",
    r"\bneed (a|an|more|some)\b",
    r"\bwhat about\b",
    r"\bcan you (make|do|cover)\b",
    r"\bкак (найти|сделать|устроить|выбрать)\b",
    r"\bпочему (никто|нет)\b",
    r"\bнет (обзора|видео|гайда|инструкции)\b",
    r"\bсделайте (видео|обзор|гайд)\b",
    r"\bаналог\b",
    r"\bпосоветуйте\b",
    r"\bнужно (видео|обзор|гайд)\b",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in PAIN_PATTERNS]


def is_pain_point(text: str) -> bool:
    return any(p.search(text) for p in _COMPILED)


def mine_pain_points(comments: list[str], limit: int = 10) -> list[str]:
    """Return de-duplicated pain-point comments, most request-like first."""
    seen: set[str] = set()
    result: list[str] = []
    for comment in comments:
        text = " ".join(comment.split())  # normalise whitespace
        if len(text) < 12 or len(text) > 300:
            continue
        key = text.lower()
        if key in seen:
            continue
        if is_pain_point(text):
            seen.add(key)
            result.append(text)
        if len(result) >= limit:
            break
    return result
