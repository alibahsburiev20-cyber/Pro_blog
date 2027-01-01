"""NicheRadar engine.

Finds, without any paid APIs:
  * niches that are currently "shooting" on YouTube,
  * recently created channels that already broke out,
  * content gaps (demand without supply) + pain points from comments.

Data is scraped with yt-dlp (no API key needed) and Google Trends
(pytrends, free). Output is three JSON files consumed by the Android app.
"""

__version__ = "0.1.0"
