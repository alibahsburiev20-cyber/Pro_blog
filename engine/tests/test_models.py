from datetime import timedelta

from nicheradar.models import Video, iso, utcnow


def make_video(**kw) -> Video:
    defaults = dict(
        video_id="abc123",
        title="Test video",
        channel_id="UC1",
        channel_name="Chan",
        published_at=iso(utcnow() - timedelta(days=10)),
        views=10000,
        likes=500,
        comments=100,
    )
    defaults.update(kw)
    return Video(**defaults)


def test_velocity_uses_age_in_days():
    video = make_video()  # 10 days old, 10k views -> 1000/day
    assert abs(video.velocity() - 1000.0) < 50


def test_velocity_floors_age_at_one_day():
    video = make_video(published_at=iso(utcnow()), views=500)
    assert video.velocity() == 500.0


def test_engagement_ratio():
    video = make_video()
    assert video.engagement() == 0.06  # (500 + 100) / 10000


def test_engagement_zero_views():
    assert make_video(views=0).engagement() == 0.0


def test_to_dict_builds_watch_url():
    data = make_video().to_dict()
    assert data["url"] == "https://www.youtube.com/watch?v=abc123"
    assert data["video_id"] == "abc123"
