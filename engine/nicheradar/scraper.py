"""YouTube scraping via yt-dlp — no API key required.

Everything here is best-effort: YouTube changes its pages often, so every
method swallows errors and returns empty results instead of crashing the
pipeline. The GitHub Actions job pins a recent yt-dlp version.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Optional

import yt_dlp

from .models import Video, iso

log = logging.getLogger(__name__)


def _entry_to_video(entry: dict, niche: str = "") -> Optional[Video]:
    video_id = entry.get("id")
    if not video_id:
        return None
    ts = entry.get("timestamp")
    if ts:
        published_at = iso(datetime.fromtimestamp(int(ts), tz=timezone.utc))
    elif entry.get("upload_date"):
        published_at = iso(
            datetime.strptime(entry["upload_date"], "%Y%m%d").replace(tzinfo=timezone.utc)
        )
    else:
        return None  # without a date we cannot compute velocity
    return Video(
        video_id=video_id,
        title=entry.get("title") or "",
        channel_id=entry.get("channel_id") or entry.get("uploader_id") or "",
        channel_name=entry.get("channel") or entry.get("uploader") or "",
        published_at=published_at,
        views=int(entry.get("view_count") or 0),
        likes=int(entry.get("like_count") or 0),
        comments=int(entry.get("comment_count") or 0),
        duration_sec=int(entry.get("duration") or 0),
        niche=niche,
        thumbnail=entry.get("thumbnail") or "",
    )


class Scraper:
    def __init__(self, quiet: bool = True, retries: int = 3):
        self._base = {
            "quiet": quiet,
            "no_warnings": quiet,
            "skip_download": True,
            "noplaylist": True,
            "socket_timeout": 30,
            "retries": retries,
            "extractor_retries": retries,
            # YouTube is aggressive about bot detection on datacenter IPs;
            # the android client is the most reliable for metadata.
            "extractor_args": {"youtube": {"player_client": ["android", "web"]}},
        }

    def _extract(self, url: str, extra: Optional[dict] = None) -> Optional[dict]:
        opts = {**self._base, **(extra or {})}
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                return ydl.extract_info(url, download=False)
        except Exception as exc:  # noqa: BLE001 - scraping must never crash the run
            log.warning("extract failed for %s: %s", url, exc)
            return None

    def search(self, query: str, max_results: int = 20, niche: str = "") -> list[Video]:
        """Search YouTube for fresh videos matching ``query``."""
        info = self._extract(f"ytsearch{max_results}:{query}")
        if not info:
            return []
        videos = []
        for entry in info.get("entries") or []:
            video = _entry_to_video(entry, niche=niche)
            if video:
                videos.append(video)
        return videos

    def fetch_channel_videos(self, channel_id: str, limit: int = 30) -> list[Video]:
        """Recent videos of a channel (flat extraction, cheap).

        Used to estimate the channel's age: the earliest video we can see
        is a proxy for the creation date (YouTube does not expose the real
        creation date to scrapers).
        """
        if not channel_id:
            return []
        info = self._extract(
            f"https://www.youtube.com/channel/{channel_id}/videos",
            {"extract_flat": True, "playlistend": limit, "noplaylist": False},
        )
        if not info:
            return []
        videos = []
        for entry in info.get("entries") or []:
            video = _entry_to_video(entry)
            if video:
                videos.append(video)
        return videos

    def fetch_comments(self, video_id: str, limit: int = 30) -> list[str]:
        """Top comments of a video (best-effort, for pain-point mining)."""
        info = self._extract(
            f"https://www.youtube.com/watch?v={video_id}",
            {"writecomments": True},
        )
        if not info:
            return []
        comments = info.get("comments") or []
        texts = [c.get("text", "").strip() for c in comments if c.get("text")]
        return texts[:limit]
