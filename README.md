# NicheRadar

Free tool for creators: finds **hot YouTube niches**, **recently created
channels that already broke out**, and **content gaps** (high demand,
little supply) — no paid APIs, no API keys.

```
┌─────────────────────────────┐      ┌──────────────────────────────┐
│ GitHub Actions (daily cron) │      │ Android app (Kotlin/Compose) │
│ Python engine + yt-dlp      │      │                              │
│  → data/niches.json         ├─────►│  reads JSON from this repo,  │
│  → data/channels.json       │      │  caches in Room (offline)    │
│  → data/gaps.json           │      │  3 tabs: Niches / Channels / │
└─────────────────────────────┘      │          Gaps                │
                                      └──────────────────────────────┘
```

## Repo layout

| Path | What it is |
|---|---|
| `engine/` | Python pipeline (yt-dlp + pytrends): collect → score → JSON |
| `engine/config/niches.yaml` | Niches/keywords to scan, edit freely |
| `data/` | Generated JSON the app consumes (committed daily by Actions) |
| `android/` | Kotlin + Jetpack Compose app |
| `.github/workflows/refresh-data.yml` | Daily data refresh (06:00 UTC) |
| `.github/workflows/build-apk.yml` | APK build on push/PR; Release on `v*` tags |

## What gets detected

- **Hot niches** — fresh videos beating older ones (velocity = views/day),
  engagement, volume → composite score 0–100.
- **Breakout channels** — young channels (age proxied by earliest fetched
  video; YouTube hides real creation dates from scrapers) whose median
  velocity is ≥ 3× their niche median.
- **Content gaps** — Google Trends demand vs. amount/staleness of existing
  videos, plus pain points mined from comments
  ("please make a video about…", "why does nobody cover…").

## Run the engine

```bash
cd engine
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'

nicheradar --mock --out ../data        # offline demo (synthetic data)
nicheradar --config config/niches.yaml --out ../data   # live scan
pytest                                  # tests
```

## Build the app

CI builds it on every push (check the *app-debug* / *app-release*
artifacts in the Actions run). Locally:

```bash
cd android
./gradlew assembleRelease   # or open android/ in Android Studio
adb install app/build/outputs/apk/release/app-release.apk
```

The app points at `DATA_BASE_URL` (default: raw `data/` on `main`).
Override with `./gradlew assembleRelease -PDATA_BASE_URL=<url>`.

## Release a new APK version

```bash
git tag v0.1.0 && git push origin v0.1.0
```

The workflow builds and attaches the release APK to a GitHub Release.

## Honest limitations

- Scraping YouTube with `yt-dlp` is a grey area w.r.t. the ToS — fine for a
  personal tool; think twice before turning it into a public service.
- YouTube periodically breaks scrapers; the daily job installs the latest
  `yt-dlp`. Datacenter IPs can hit rate limits, so the keyword list is kept
  modest.
- Channel "age" and subscriber counts are proxies (see above) — velocity
  and engagement are the reliable signals.
