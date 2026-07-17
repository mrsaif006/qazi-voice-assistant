"""Playwright-backed browser automation tools."""

from __future__ import annotations

import webbrowser
from urllib.parse import quote_plus

from config import BrowserConfig
from core.logger import get_logger

LOG = get_logger(__name__)


class BrowserTool:
    """Lazy browser automation facade with persistent profile support."""

    def __init__(self, config: BrowserConfig) -> None:
        self.config = config
        self._playwright = None
        self._context = None
        self._page = None

    def open_url(self, url: str) -> None:
        """Open a URL, using Playwright when available and webbrowser as fallback."""
        target = url if url.startswith("http") else f"https://{url}"
        try:
            self.page.goto(target, wait_until="domcontentloaded")
        except Exception:
            LOG.exception("playwright open_url failed; falling back to default browser")
            webbrowser.open(target)

    def search(self, query: str) -> None:
        """Search Google in the browser."""
        self.open_url(f"https://www.google.com/search?q={quote_plus(query)}")

    def click(self, selector: str) -> None:
        """Click a reliable selector on the current page."""
        self.page.locator(selector).first.click(timeout=self.config.default_timeout)

    def read_page(self) -> str:
        """Extract readable text from the current page."""
        return self.page.locator("body").inner_text(timeout=self.config.default_timeout)

    @property
    def page(self):
        """Return the active Playwright page, creating it lazily."""
        if self._page and not self._page.is_closed():
            return self._page

        from playwright.sync_api import sync_playwright

        self.config.user_data_dir.mkdir(parents=True, exist_ok=True)
        self._playwright = sync_playwright().start()
        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(self.config.user_data_dir),
            headless=self.config.headless,
            viewport={"width": self.config.viewport_width, "height": self.config.viewport_height},
            slow_mo=self.config.slow_mo,
        )
        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
        return self._page
