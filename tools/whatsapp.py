"""WhatsApp — Playwright Web automation (reliable CSS selectors, persistent login)."""

import time
from pathlib import Path

# Lazy-loaded persistent browser session
_BROWSER = None
_CONTEXT = None
_PAGE = None

USER_DATA = Path.home() / ".qazi_whatsapp_profile"


def _get_page():
    """Return WhatsApp Web page (lazy init, persistent login)."""
    global _BROWSER, _CONTEXT, _PAGE
    if _PAGE and not _PAGE.is_closed():
        return _PAGE

    from playwright.sync_api import sync_playwright

    _playwright = sync_playwright().start()
    USER_DATA.mkdir(parents=True, exist_ok=True)

    _BROWSER = _playwright.chromium.launch_persistent_context(
        user_data_dir=str(USER_DATA),
        headless=False,
        viewport={"width": 1100, "height": 800},
        args=["--no-sandbox"],
    )
    _CONTEXT = _BROWSER

    # Reuse existing page or create new
    pages = _CONTEXT.pages
    _PAGE = pages[0] if pages else _CONTEXT.new_page()

    # Navigate to WhatsApp Web
    if "web.whatsapp.com" not in (_PAGE.url or ""):
        _PAGE.goto("https://web.whatsapp.com", wait_until="domcontentloaded")
        print("  📱 WhatsApp Web — QR scan karo agar login nahi hai")

    # Wait for main UI to be ready (either chat list or QR code)
    try:
        _PAGE.wait_for_selector(
            'div[data-testid="chat-list"], canvas[aria-label="Scan me!"]',
            timeout=15000,
        )
    except Exception:
        pass  # already loaded, or QR might be visible

    return _PAGE


def whatsapp_send(arg: str) -> str | None:
    """arg = 'name | message'. Opens chat + sends message via WhatsApp Web.
    PURELY name or number → chat opens, no message sent.
    Name is empty → error."""
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    name, _, msg = (p.strip() for p in arg.partition("|"))
    if not name:
        return "kiska naam bolna tha yar?"

    try:
        page = _get_page()

        # ── Step 1: Click search box ──
        search_box = page.wait_for_selector(
            'div[contenteditable="true"][role="textbox"]',
            timeout=8000,
        )
        search_box.click()
        time.sleep(0.3)

        # ── Step 2: Clear + type name ──
        # Select all + delete
        page.keyboard.press("Meta+a")
        page.keyboard.press("Backspace")
        time.sleep(0.15)
        page.keyboard.type(name, delay=50)
        time.sleep(1.8)  # WhatsApp indexing needs time

        # ── Step 3: Click first search result ──
        # WhatsApp Web shows contact in left pane after search
        # Try multiple selectors
        chat_opened = False
        for selector in [
            'span[title]',                       # contact name in left pane
            'div[role="listitem"] span[dir="auto"]',  # contact row
        ]:
            try:
                el = page.wait_for_selector(selector, timeout=3000)
                if el:
                    el.click()
                    time.sleep(0.8)
                    chat_opened = True
                    break
            except PlaywrightTimeout:
                continue

        if not chat_opened:
            # Last resort: press Enter to select top result
            page.keyboard.press("ArrowDown")
            time.sleep(0.3)
            page.keyboard.press("Enter")
            time.sleep(0.8)

        # ── Step 4: Send message (if any) ──
        if not msg:
            return None  # sirf chat open karni thi

        time.sleep(0.5)

        # Find message input
        msg_box = page.wait_for_selector(
            'footer div[contenteditable="true"]',
            timeout=5000,
        )
        if not msg_box:
            return "message box nahi mila WhatsApp Web mein"

        msg_box.click()
        time.sleep(0.15)

        # Type & send
        page.keyboard.type(msg, delay=30)
        time.sleep(0.2)
        page.keyboard.press("Enter")

        return None

    except PlaywrightTimeout:
        return "WhatsApp Web load nahi hua — QR scan karo ya net check karo"
    except Exception as e:
        return f"whatsapp masla: {type(e).__name__}"
