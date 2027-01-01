from datetime import timedelta

from nicheradar import scoring
from nicheradar.models import Channel, Video, iso, utcnow


def video(age_days: float, velocity: float, **kw) -> Video:
    defaults = dict(
        video_id=f"v{age_days}_{velocity}",
        title="t",
        channel_id="UC1",
        channel_name="Chan",
        published_at=iso(utcnow() - timedelta(days=age_days)),
        views=int(velocity * max(1.0, age_days)),
        likes=int(velocity * max(1.0, age_days) * 0.05),
        comments=0,
    )
    defaults.update(kw)
    return Video(**defaults)


def channel(age_days: float, median_velocity: float, **kw) -> Channel:
    defaults = dict(
        channel_id="UC1",
        name="Chan",
        niche="Test",
        first_video_at=iso(utcnow() - timedelta(days=age_days)),
        age_days=age_days,
        video_count=5,
        median_velocity=median_velocity,
        median_engagement=0.05,
        total_views=100000,
    )
    defaults.update(kw)
    return Channel(**defaults)


def test_median_empty_is_zero():
    assert scoring.median([]) == 0.0
    assert scoring.percentile([], 90) == 0.0


def test_niche_growth_detects_heating():
    videos = (
        [video(age_days=25, velocity=100) for _ in range(4)]  # old, slow
        + [video(age_days=3, velocity=900) for _ in range(4)]  # fresh, fast
    )
    assert scoring.niche_growth(videos) > 5.0


def test_niche_growth_flat_is_one():
    videos = [video(age_days=10 + i, velocity=500) for i in range(6)]
    assert abs(scoring.niche_growth(videos) - 1.0) < 0.6


def test_is_breakout_requires_youth_and_velocity():
    niche_median = 1000.0
    young_fast = channel(age_days=60, median_velocity=5000)
    old_fast = channel(age_days=900, median_velocity=5000)
    young_slow = channel(age_days=60, median_velocity=1500)
    assert scoring.is_breakout(young_fast, niche_median)
    assert not scoring.is_breakout(old_fast, niche_median)
    assert not scoring.is_breakout(young_slow, niche_median)


def test_scores_within_bounds():
    niche = scoring.build_niche("Test", ["kw"], [video(5, 2000) for _ in range(6)])
    assert 0.0 <= niche.score <= 100.0
    chan = scoring.build_channel("UC1", "Chan", "Test", [video(5, 2000)], 1000.0)
    assert chan is not None and 0.0 <= chan.score <= 100.0


def test_gap_score_prefers_high_demand_low_supply_stale():
    low = scoring.gap_score(demand=80, supply=500, avg_content_age_days=30)
    high = scoring.gap_score(demand=80, supply=20, avg_content_age_days=600)
    assert high > low
    assert scoring.gap_score(demand=0, supply=1, avg_content_age_days=365) == 0.0


def test_build_channel_age_from_first_video():
    videos = [video(age_days=20, velocity=100), video(age_days=3, velocity=200)]
    chan = scoring.build_channel("UC1", "Chan", "Test", videos, 100.0)
    assert chan is not None
    assert 19.0 < chan.age_days < 20.1  # epsilon: age is computed "now"
    assert chan.video_count == 2
