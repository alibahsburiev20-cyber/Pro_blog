"""Synthetic data generator.

Lets the pipeline (and the Android app) run fully offline: deterministic
seed, realistic distributions, a few obvious breakouts and gaps so the
scoring logic can be verified without touching YouTube.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from .models import Video, iso

NICHE_NAMES = [
    "AI Tools & Automation",
    "Personal Finance & Investing",
    "Fitness & Health",
    "Tech Reviews & Gadgets",
    "Gaming",
    "Cooking & Food",
    "Travel",
    "Music Production",
    "Coding & Programming",
    "Business & Marketing",
    "Science & Education",
    "True Crime & Stories",
]

CHANNEL_WORDS = ["Daily", "Pro", "Lab", "Hub", "Guide", "Studio", "Now", "Works", "Mind", "Craft"]
TOPIC_WORDS = ["beginners", "2026", "free", "step by step", "mistakes", "vs", "routine", "tools", "guide", "review"]

PAIN_COMMENTS = [
    "How do I start with this as a complete beginner?",
    "Please make a video about the free alternatives, nobody covers them",
    "Why does nobody talk about the budget option?",
    "Looking for a good routine for busy people, any recommendations?",
    "Can you cover how to automate this without coding?",
    "What about the version for small apartments?",
    "Как найти нормальный гайд по этой теме?",
    "Посоветуйте, с чего начать новичку",
    "Почему никто не снимает про это?",
    "Сделайте видео про бесплатные аналоги, пожалуйста",
    "This is great but how do I do step 3 on mobile?",
    "Need a checklist for this, can you make one?",
]


def generate_videos(seed: int = 42, now: datetime | None = None) -> list[Video]:
    rng = random.Random(seed)
    now = now or datetime.now(timezone.utc)
    videos: list[Video] = []

    for niche_idx, niche in enumerate(NICHE_NAMES):
        # 8-14 channels per niche; ~25% are young breakouts.
        n_channels = rng.randint(8, 14)
        for ch_idx in range(n_channels):
            is_breakout = rng.random() < 0.25
            channel_age_days = rng.randint(30, 300) if is_breakout else rng.randint(400, 2000)
            base_velocity = rng.uniform(8000, 40000) if is_breakout else rng.uniform(200, 3000)
            channel_id = f"UC{niche_idx:02d}{ch_idx:03d}mock"
            channel_name = f"{niche.split()[0]} {rng.choice(CHANNEL_WORDS)} {ch_idx + 1}"
            n_videos = rng.randint(3, 12) if is_breakout else rng.randint(5, 20)
            for v_idx in range(n_videos):
                # Span the channel's whole lifetime (not just the last 30d)
                # so the "first video" age proxy is realistic in mock mode.
                age = rng.uniform(1, max(2, channel_age_days))
                published = now - timedelta(days=age)
                velocity = max(10.0, rng.gauss(base_velocity, base_velocity * 0.4))
                views = int(velocity * age)
                engagement = rng.uniform(0.02, 0.12)
                likes = int(views * engagement * 0.9)
                comments = int(views * engagement * 0.1)
                videos.append(
                    Video(
                        video_id=f"mock{niche_idx:02d}{ch_idx:03d}{v_idx:03d}",
                        title=f"{niche.split()[0]} {rng.choice(TOPIC_WORDS)} #{v_idx + 1}",
                        channel_id=channel_id,
                        channel_name=channel_name,
                        published_at=iso(published),
                        views=views,
                        likes=likes,
                        comments=comments,
                        duration_sec=rng.randint(180, 1200),
                        niche=niche,
                        thumbnail=f"https://i.ytimg.com/vi/mock{niche_idx:02d}{ch_idx:03d}{v_idx:03d}/hqdefault.jpg",
                    )
                )
    return videos


def generate_trends(seed: int = 42) -> dict[str, float]:
    rng = random.Random(seed + 1)
    return {niche: round(rng.uniform(20, 95), 1) for niche in NICHE_NAMES}


def generate_gap_topics(seed: int = 42) -> list[str]:
    rng = random.Random(seed + 2)
    topics = []
    for niche in NICHE_NAMES:
        for _ in range(rng.randint(1, 3)):
            topics.append(f"{niche.split()[0].lower()} {rng.choice(TOPIC_WORDS)}")
    return topics


def generate_comments(seed: int = 42) -> list[str]:
    rng = random.Random(seed + 3)
    comments = list(PAIN_COMMENTS)
    comments += [f"Great video, thanks for sharing #{i}" for i in range(20)]
    rng.shuffle(comments)
    return comments
