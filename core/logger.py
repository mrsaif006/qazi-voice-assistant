"""
Qazi AI — Structured Logging
=============================
Module-level logger factory with rotation, JSON and console output.
Usage:  from core.logger import get_logger
        log = get_logger(__name__)
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from config import logging_cfg


class QaziFormatter(logging.Formatter):
    """Color-coded console + clean file formatting."""

    COLORS = {
        "DEBUG": "\033[36m",     # cyan
        "INFO": "\033[32m",      # green
        "WARNING": "\033[33m",   # yellow
        "ERROR": "\033[31m",     # red
        "CRITICAL": "\033[35m",  # magenta
    }
    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        if sys.stderr.isatty():
            color = self.COLORS.get(record.levelname, "")
            record.levelname = f"{color}{record.levelname}{self.RESET}"
        return super().format(record)


def _build_root_logger() -> logging.Logger:
    """Configure and return the root Qazi logger."""
    logger = logging.getLogger("qazi")
    logger.setLevel(getattr(logging, logging_cfg.level.upper(), logging.INFO))

    if logger.handlers:
        return logger  # already configured

    # Console handler — color if TTY
    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(QaziFormatter(logging_cfg.format))
    console.setLevel(logging.DEBUG)
    logger.addHandler(console)

    # File handler — rotation
    log_file = Path(logging_cfg.file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=logging_cfg.max_size_mb * 1024 * 1024,
        backupCount=logging_cfg.backup_count,
    )
    file_handler.setFormatter(logging.Formatter(logging_cfg.format))
    file_handler.setLevel(logging.DEBUG)
    logger.addHandler(file_handler)

    return logger


# Root Qazi logger (internal)
_ROOT = _build_root_logger()


def get_logger(name: str) -> logging.Logger:
    """
    Get a child logger under 'qazi' namespace.

    >>> log = get_logger(__name__)
    >>> log.info("app started")
    >>> log.error("something broke", exc_info=True)
    """
    return _ROOT.getChild(name)
