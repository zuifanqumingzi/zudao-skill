import logging
import os
import sys
from pathlib import Path

_LOG_DIR = Path(os.getenv("VENDORED_BILINOTE_LOG_DIR", "logs"))
_LOG_DIR.mkdir(parents=True, exist_ok=True)

_formatter = logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

_console_handler = logging.StreamHandler(sys.stdout)
_console_handler.setFormatter(_formatter)

_file_handler = logging.FileHandler(_LOG_DIR / "bilinote.log", encoding="utf-8")
_file_handler.setFormatter(_formatter)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        logger.addHandler(_console_handler)
        logger.addHandler(_file_handler)
        logger.propagate = False
    return logger
