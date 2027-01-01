import json

from nicheradar.config import Config
from nicheradar.pipeline import run


def test_mock_pipeline_writes_three_files(tmp_path):
    summary = run(Config(), tmp_path, mock_mode=True)

    assert summary["niches"] > 0
    assert summary["channels"] > 0
    assert summary["gaps"] > 0

    for filename in ("niches.json", "channels.json", "gaps.json"):
        payload = json.loads((tmp_path / filename).read_text(encoding="utf-8"))
        assert payload["schema_version"] == 1
        assert payload["generated_at"]
        assert len(payload["items"]) > 0

    niches = json.loads((tmp_path / "niches.json").read_text(encoding="utf-8"))["items"]
    # Sorted by score, descending.
    scores = [n["score"] for n in niches]
    assert scores == sorted(scores, reverse=True)
    assert 0.0 <= niches[0]["score"] <= 100.0
    assert niches[0]["top_videos"], "niche must carry top videos"

    channels = json.loads((tmp_path / "channels.json").read_text(encoding="utf-8"))["items"]
    assert channels[0]["top_video"] is not None
    assert channels[0]["url"].startswith("https://www.youtube.com/")

    gaps = json.loads((tmp_path / "gaps.json").read_text(encoding="utf-8"))["items"]
    assert gaps[0]["pain_points"] is not None
