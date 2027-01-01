"""Scoring logic: what makes a niche "hot", a channel a "breakout",
and a topic a "gap". Pure functions — no I/O, fully unit-tested.
"""

from __future__ import annotations

import math
import statistics
from typing import Iterable, Optional

from .models import Channel, Gap, Niche, Video

# A channel younger than this (by first-video proxy) can be a breakout.
MAX_BREAKOUT_AGE_DAYS = 365.0
# Its median velocity must beat the niche median by at least this factor.
MIN_BREAKOUT_VELOCITY_RATIO = 3.0


def median(values: Iterable[float]) -> float:
    vals = [float(v) for v in values]
    return statistics.median(vals) if vals else 0.0


def percentile(values: Iterable[float], pct: float) -> float:
    """Simple nearest-rank percentile, pct in [0, 100]."""
    vals = sorted(float(v) for v in values)
    if not vals:
        return 0.0
    idx = min(len(vals) - 1, max(0, math.ceil(pct / 100.0 * len(vals)) - 1))
    return vals[idx]


def niche_growth(videos: list[Video]) -> float:
    """Week-over-week style growth proxy.

    Splits videos into the freshest half and the older half (by age) and
    compares their median velocities. > 1 means fresh content is
    outperforming older content — the niche is heating up.
    """
    if len(videos) < 4:
        return 1.0
    # Oldest first: first half = older videos, second half = freshest.
    ordered = sorted(videos, key=lambda v: v.age_days(), reverse=True)
    half = len(ordered) // 2
    older, fresher = ordered[:half], ordered[half:]
    old_med = median(v.velocity() for v in older)
    new_med = median(v.velocity() for v in fresher)
    if old_med <= 0:
        return 1.0
    return new_med / old_med


def niche_score(niche: Niche) -> float:
    """0..100 composite: velocity (log-scaled), growth, engagement, volume."""
    vel = math.log10(niche.median_velocity + 1.0) / 6.0  # ~1M views/day -> 1.0
    growth = min(niche.growth, 3.0) / 3.0
    eng = min(niche.median_engagement / 0.10, 1.0)  # 10% engagement -> 1.0
    vol = min(math.log10(niche.video_count + 1.0) / 2.0, 1.0)
    return round(100.0 * (0.45 * vel + 0.25 * growth + 0.20 * eng + 0.10 * vol), 1)


def channel_score(channel: Channel, niche_median_velocity: float) -> float:
    """0..100. Rewards young channels whose median velocity crushes the niche."""
    ratio = (
        channel.median_velocity / niche_median_velocity
        if niche_median_velocity > 0
        else 0.0
    )
    vel_part = min(math.log10(ratio + 1.0) / math.log10(MIN_BREAKOUT_VELOCITY_RATIO + 1.0), 1.0)
    youth_part = max(0.0, 1.0 - channel.age_days / (MAX_BREAKOUT_AGE_DAYS * 2.0))
    eng_part = min(channel.median_engagement / 0.10, 1.0)
    vol_part = min(math.log10(channel.video_count + 1.0) / 2.0, 1.0)
    return round(100.0 * (0.50 * vel_part + 0.25 * youth_part + 0.15 * eng_part + 0.10 * vol_part), 1)


def is_breakout(channel: Channel, niche_median_velocity: float) -> bool:
    if channel.age_days > MAX_BREAKOUT_AGE_DAYS:
        return False
    if niche_median_velocity <= 0:
        return False
    return channel.median_velocity >= MIN_BREAKOUT_VELOCITY_RATIO * niche_median_velocity


def gap_score(demand: float, supply: int, avg_content_age_days: float) -> float:
    """Demand per unit of supply, boosted when existing content is stale.

    demand: 0..100 (Trends interest). supply: competing video count.
    Fresh content (low avg age) means the gap is already closing.
    """
    if demand <= 0:
        return 0.0
    freshness = 1.0 + min(avg_content_age_days / 365.0, 1.0)  # up to 2x for year-old content
    return round(demand * freshness / math.log10(supply + 10.0), 1)


def build_niche(name: str, keywords: list[str], videos: list[Video]) -> Niche:
    niche = Niche(
        name=name,
        keywords=keywords,
        video_count=len(videos),
        median_velocity=median(v.velocity() for v in videos),
        median_engagement=median(v.engagement() for v in videos),
        total_views=sum(v.views for v in videos),
        growth=niche_growth(videos),
        score=0.0,
        top_videos=sorted(videos, key=lambda v: v.velocity(), reverse=True)[:5],
    )
    niche.score = niche_score(niche)
    return niche


def build_channel(
    channel_id: str,
    name: str,
    niche: str,
    videos: list[Video],
    niche_median_velocity: float,
) -> Optional[Channel]:
    if not videos:
        return None
    first = min(videos, key=lambda v: v.published_at)
    channel = Channel(
        channel_id=channel_id,
        name=name,
        niche=niche,
        first_video_at=first.published_at,
        age_days=first.age_days(),
        video_count=len(videos),
        median_velocity=median(v.velocity() for v in videos),
        median_engagement=median(v.engagement() for v in videos),
        total_views=sum(v.views for v in videos),
        top_video=max(videos, key=lambda v: v.velocity()),
    )
    channel.score = channel_score(channel, niche_median_velocity)
    return channel


def build_gap(
    topic: str,
    demand: float,
    supply: int,
    avg_content_age_days: float,
    pain_points: Optional[list[str]] = None,
) -> Gap:
    return Gap(
        topic=topic,
        demand=demand,
        supply=supply,
        avg_content_age_days=avg_content_age_days,
        score=gap_score(demand, supply, avg_content_age_days),
        pain_points=pain_points or [],
    )
