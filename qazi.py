"""Compatibility wrapper for the new Qazi application entrypoint."""

from __future__ import annotations

from app import main


if __name__ == "__main__":
    raise SystemExit(main())
