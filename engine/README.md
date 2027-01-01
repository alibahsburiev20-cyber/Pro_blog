# NicheRadar engine

Python pipeline that finds, **without any paid APIs or keys**:

1. **Hot niches** — YouTube topics whose fresh videos are outperforming older ones.
2. **Breakout channels** — recently created channels whose median views/day
   crushes their niche median.
3. **Content gaps** — topics with high search demand (Google Trends, free)
   but little/stale supply, plus pain points mined from comments
   ("please make a video about…", "why does nobody cover…").

Data sources: [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) for YouTube search,
channel videos and comments; [`pytrends`](https://pypi.org/project/pytrends/)
for Google Trends interest and rising related queries.

## Run

```bash
cd engine
python -m venv .venv && . .venv/bin/activate
pip install -e .

# Offline demo with synthetic data:
nicheradar --mock --out ../data

# Live scan (needs internet):
nicheradar --config config/niches.yaml --out ../data
```

Output: `niches.json`, `channels.json`, `gaps.json` in the output directory —
this is exactly what the Android app consumes.

## Tests

```bash
pip install -e '.[dev]'
pytest
```

## How scoring works

- `velocity` = views / days since publication (age floored at 1 day)
- `engagement` = (likes + comments) / views
- Niche growth = median velocity of the fresher half of videos /
  median velocity of the older half (> 1 = heating up)
- A channel is a **breakout** when it is younger than ~1 year (proxy: age of
  its earliest fetched video — YouTube does not expose the real creation
  date to scrapers) and its median velocity is ≥ 3× the niche median.
- Gap score = Trends demand × staleness bonus / log(supply).

## Limitations

Scraping YouTube is a grey area w.r.t. the ToS — fine for a personal tool,
not for a public high-load service. `yt-dlp` breaks occasionally; the daily
GitHub Actions job always installs the latest release. Runner IPs can hit
rate limits, so keyword volume is kept modest in `config/niches.yaml`.
