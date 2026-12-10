import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def logs_config() -> None:
    log_dir = Path(__file__).resolve().parents[1] / "logs"
    log_path = log_dir / "logger.log"
    log_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            RotatingFileHandler(
                log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
            ),
        ],
    )
