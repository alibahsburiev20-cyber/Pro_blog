"""Command line entry point: ``nicheradar`` / ``python -m nicheradar.cli``."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .config import load_config
from .pipeline import run


def _default_config() -> Path:
    return Path(__file__).resolve().parent.parent / "config" / "niches.yaml"


def _default_out() -> Path:
    # engine/nicheradar/cli.py -> repo root = parents[2]
    return Path(__file__).resolve().parents[2] / "data"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nicheradar", description=__doc__)
    parser.add_argument("--config", type=Path, default=_default_config(),
                        help="path to niches.yaml")
    parser.add_argument("--out", type=Path, default=_default_out(),
                        help="directory for niches.json / channels.json / gaps.json")
    parser.add_argument("--mock", action="store_true",
                        help="use synthetic data (offline, deterministic)")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    log = logging.getLogger("nicheradar.cli")

    config = load_config(args.config)
    log.info("config: %s (%d niches)", args.config, len(config.niches))
    summary = run(config, args.out, mock_mode=args.mock)
    log.info("done: %s", summary)
    print(
        f"generated_at={summary['generated_at']} videos={summary['videos']} "
        f"niches={summary['niches']} channels={summary['channels']} "
        f"gaps={summary['gaps']} breakouts={summary['breakouts']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
