"""Loads the niche configuration (engine/config/niches.yaml)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class NicheConfig:
    name: str
    keywords: list[str]
    geo: str = "US"
    lang: str = "en"


@dataclass
class Config:
    niches: list[NicheConfig] = field(default_factory=list)
    max_age_days: int = 30
    max_results_per_keyword: int = 20
    max_channels: int = 50
    top_videos_for_comments: int = 3
    comments_per_video: int = 30


def load_config(path: str | Path) -> Config:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    settings = data.get("settings", {}) or {}
    niches = [
        NicheConfig(
            name=n["name"],
            keywords=list(n.get("keywords", [])),
            geo=n.get("geo", "US"),
            lang=n.get("lang", "en"),
        )
        for n in data.get("niches", [])
        if n.get("name") and n.get("keywords")
    ]
    return Config(
        niches=niches,
        max_age_days=int(settings.get("max_age_days", 30)),
        max_results_per_keyword=int(settings.get("max_results_per_keyword", 20)),
        max_channels=int(settings.get("max_channels", 50)),
        top_videos_for_comments=int(settings.get("top_videos_for_comments", 3)),
        comments_per_video=int(settings.get("comments_per_video", 30)),
    )
