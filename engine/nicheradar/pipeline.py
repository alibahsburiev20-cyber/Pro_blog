"""Pipeline: collect -> score -> write JSON.

Live mode scrapes YouTube with yt-dlp and Google Trends with pytrends.
Mock mode uses synthetic data (offline, deterministic) — handy for tests
and for previewing the app without network access.
"""

from __future__ import annotations

import json
import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import mock, scoring
from .comments import mine_pain_points
from .config import Config
from .models import Video, iso, utcnow
from .scraper import Scraper
from .trends import TrendsClient

log = logging.getLogger(__name__)

SCHEMA_VERSION = 1


def _filter_fresh(videos: list[Video], max_age_days: int, now: datetime) -> list[Video]:
    cutoff = now - timedelta(days=max_age_days)
    return [v for v in videos if v.published_at and v.published_at >= iso(cutoff)]


def _collect_live(config: Config, now: datetime) -> tuple[list[Video], dict[str, float], list[str], list[str]]:
    scraper = Scraper()
    trends = TrendsClient()
    videos: list[Video] = []
    demand: dict[str, float] = {}
    gap_topics: list[str] = []
    all_comments: list[str] = []

    for niche_cfg in config.niches:
        log.info("scanning niche: %s", niche_cfg.name)
        for keyword in niche_cfg.keywords:
            found = scraper.search(keyword, config.max_results_per_keyword, niche=niche_cfg.name)
            videos.extend(found)
            log.info("  %r -> %d videos", keyword, len(found))

        # Demand signal for the niche + related rising queries as gap topics.
        interest = trends.interest(niche_cfg.keywords, geo=niche_cfg.geo)
        for kw, value in interest.items():
            demand[kw] = max(demand.get(kw, 0.0), value)
        for keyword in niche_cfg.keywords[:2]:
            gap_topics.extend(trends.related_queries(keyword, geo=niche_cfg.geo))

        # Pain points from the hottest videos of the niche.
        niche_videos = [v for v in videos if v.niche == niche_cfg.name]
        hottest = sorted(niche_videos, key=lambda v: v.velocity(), reverse=True)[
            : config.top_videos_for_comments
        ]
        for video in hottest:
            all_comments.extend(scraper.fetch_comments(video.video_id, config.comments_per_video))

    # De-duplicate videos across keywords.
    by_id = {v.video_id: v for v in videos if v.video_id}
    videos = _filter_fresh(list(by_id.values()), config.max_age_days, now)
    return videos, demand, sorted(set(gap_topics)), all_comments


def _collect_mock(config: Config) -> tuple[list[Video], dict[str, float], list[str], list[str]]:
    videos = mock.generate_videos(now=utcnow())
    demand = mock.generate_trends()
    gap_topics = mock.generate_gap_topics()
    comments = mock.generate_comments()
    return videos, demand, gap_topics, comments


def run(config: Config, out_dir: str | Path, mock_mode: bool = False) -> dict:
    now = utcnow()
    if mock_mode:
        videos, demand, gap_topics, comments = _collect_mock(config)
    else:
        videos, demand, gap_topics, comments = _collect_live(config, now)

    log.info("collected %d fresh videos", len(videos))

    # --- Niches -----------------------------------------------------------
    by_niche: dict[str, list[Video]] = defaultdict(list)
    for video in videos:
        by_niche[video.niche or "Uncategorized"].append(video)

    niches = []
    niche_median_velocity: dict[str, float] = {}
    for name, niche_videos in by_niche.items():
        keywords = next((n.keywords for n in config.niches if n.name == name), [])
        niche = scoring.build_niche(name, keywords, niche_videos)
        niches.append(niche)
        niche_median_velocity[name] = niche.median_velocity
    niches.sort(key=lambda n: n.score, reverse=True)

    # --- Channels ---------------------------------------------------------
    by_channel: dict[tuple[str, str], list[Video]] = defaultdict(list)
    for video in videos:
        by_channel[(video.channel_id, video.niche)].append(video)

    channels = []
    for (channel_id, niche_name), channel_videos in by_channel.items():
        channel = scoring.build_channel(
            channel_id=channel_id,
            name=channel_videos[0].channel_name,
            niche=niche_name,
            videos=channel_videos,
            niche_median_velocity=niche_median_velocity.get(niche_name, 0.0),
        )
        if channel:
            channels.append(channel)

    if not mock_mode:
        _enrich_channel_ages(channels, niche_median_velocity)

    channels.sort(key=lambda c: c.score, reverse=True)
    channels = channels[: config.max_channels]

    # --- Gaps -------------------------------------------------------------
    pain_points = mine_pain_points(comments)
    gaps = []
    for topic in gap_topics:
        topic_demand = demand.get(topic, 50.0)
        # Supply: how many collected videos mention the topic's first word.
        supply = sum(1 for v in videos if topic.split()[0].lower() in v.title.lower())
        supply = max(supply, 1)
        ages = [v.age_days() for v in videos if topic.split()[0].lower() in v.title.lower()]
        avg_age = sum(ages) / len(ages) if ages else 180.0
        gaps.append(
            scoring.build_gap(topic, topic_demand, supply, avg_age, pain_points[:5])
        )
    gaps.sort(key=lambda g: g.score, reverse=True)
    gaps = gaps[:20]

    # --- Write JSON -------------------------------------------------------
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    generated_at = iso(now)
    payloads = {
        "niches.json": {"schema_version": SCHEMA_VERSION, "generated_at": generated_at,
                        "items": [n.to_dict() for n in niches]},
        "channels.json": {"schema_version": SCHEMA_VERSION, "generated_at": generated_at,
                          "items": [c.to_dict() for c in channels]},
        "gaps.json": {"schema_version": SCHEMA_VERSION, "generated_at": generated_at,
                      "items": [g.to_dict() for g in gaps]},
    }
    for filename, payload in payloads.items():
        (out / filename).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        log.info("wrote %s (%d items)", filename, len(payload["items"]))

    return {
        "generated_at": generated_at,
        "videos": len(videos),
        "niches": len(niches),
        "channels": len(channels),
        "gaps": len(gaps),
        "breakouts": sum(
            1
            for c in channels
            if scoring.is_breakout(c, niche_median_velocity.get(c.niche, 0.0))
        ),
    }
