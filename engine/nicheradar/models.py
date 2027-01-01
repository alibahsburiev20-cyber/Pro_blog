"""Data models for the NicheRadar engine.

Everything is a plain dataclass so it serialises to JSON with ``asdict``
and maps 1:1 to the Kotlin data classes in the Android app.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    """ISO-8601 in UTC, e.g. 2026-01-01T12:00:00Z."""
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(value: str) -> datetime:
    """Parse an ISO-8601 string (with or without trailing Z)."""
    value = value.strip()
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


@dataclass
class Video:
    video_id: str
    title: str
    channel_id: str
    channel_name: str
    published_at: str  # ISO-8601 UTC
    views: int = 0
    likes: int = 0
    comments: int = 0
    duration_sec: int = 0
    niche: str = ""
    url: str = ""
    thumbnail: str = ""

    def age_days(self, now: Optional[datetime] = None) -> float:
        now = now or utcnow()
        return max(0.0, (now - parse_iso(self.published_at)).total_seconds() / 86400.0)

    def velocity(self, now: Optional[datetime] = None) -> float:
        """Views per day since publication (age floored at 1 day)."""
        return self.views / max(1.0, self.age_days(now))

    def engagement(self) -> float:
        """(likes + comments) / views, 0..1."""
        if self.views <= 0:
            return 0.0
        return (self.likes + self.comments) / self.views

    def to_dict(self) -> dict:
        return {
            "video_id": self.video_id,
            "title": self.title,
            "channel_id": self.channel_id,
            "channel_name": self.channel_name,
            "published_at": self.published_at,
            "views": self.views,
            "likes": self.likes,
            "comments": self.comments,
            "duration_sec": self.duration_sec,
            "niche": self.niche,
            "url": self.url or f"https://www.youtube.com/watch?v={self.video_id}",
            "thumbnail": self.thumbnail,
        }


@dataclass
class Channel:
    channel_id: str
    name: str
    niche: str
    first_video_at: str  # ISO-8601 UTC, proxy for channel creation date
    age_days: float
    video_count: int
    median_velocity: float
    median_engagement: float
    total_views: int
    score: float = 0.0
    url: str = ""
    top_video: Optional[Video] = None

    def to_dict(self) -> dict:
        return {
            "channel_id": self.channel_id,
            "name": self.name,
            "niche": self.niche,
            "url": self.url or f"https://www.youtube.com/channel/{self.channel_id}",
            "first_video_at": self.first_video_at,
            "age_days": round(self.age_days, 1),
            "video_count": self.video_count,
            "median_velocity": round(self.median_velocity, 1),
            "median_engagement": round(self.median_engagement, 4),
            "total_views": self.total_views,
            "score": round(self.score, 1),
            "top_video": self.top_video.to_dict() if self.top_video else None,
        }


@dataclass
class Niche:
    name: str
    keywords: list[str]
    video_count: int
    median_velocity: float
    median_engagement: float
    total_views: int
    growth: float  # recent-half velocity / older-half velocity
    score: float
    top_videos: list[Video] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "keywords": self.keywords,
            "video_count": self.video_count,
            "median_velocity": round(self.median_velocity, 1),
            "median_engagement": round(self.median_engagement, 4),
            "total_views": self.total_views,
            "growth": round(self.growth, 2),
            "score": round(self.score, 1),
            "top_videos": [v.to_dict() for v in self.top_videos],
        }


@dataclass
class Gap:
    topic: str
    demand: float  # 0..100, Google Trends interest (or autocomplete proxy)
    supply: int  # number of competing videos found
    avg_content_age_days: float  # how old the existing content is
    score: float  # demand / supply, freshness-weighted
    pain_points: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "demand": round(self.demand, 1),
            "supply": self.supply,
            "avg_content_age_days": round(self.avg_content_age_days, 1),
            "score": round(self.score, 1),
            "pain_points": self.pain_points,
        }
