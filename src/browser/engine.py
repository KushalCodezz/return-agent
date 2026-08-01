"""
Browser engine — manages Playwright lifecycle, context creation,
session persistence, screenshot capture, error recovery.

Fixed:
  - Removed GPU-disabling flags that caused visual lag
  - Added proper window sizing and position
  - Smooth rendering flags enabled
  - Hardware acceleration kept on for visible runs
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional

from playwright.async_api import Browser, BrowserContext, Page, Playwright, async_playwright

from .stealth import apply_stealth, get_random_ua, get_random_viewport

logger = logging.getLogger(__name__)


class BrowserEngine:
    def __init__(
        self,
        headless: bool = False,
        user_data_dir: Optional[Path] = None,
        screenshot_dir: Optional[Path] = None,
    ):
        self.headless = headless
        self.user_data_dir = user_data_dir or Path("./browser_data")
        self.screenshot_dir = screenshot_dir or Path("./screenshots")
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.user_data_dir.mkdir(parents=True, exist_ok=True)

        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._contexts: dict[str, BrowserContext] = {}

    async def start(self) -> None:
        if self._browser is not None:
            return

        self._playwright = await async_playwright().start()
        logger.info("Launching Chromium browser (headless=%s)", self.headless)

        # Only disable automation detection flags — keep GPU/rendering intact
        # so the visible browser is smooth and not laggy
        args = [
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            # Window position — top-left so user can see it clearly
            "--window-position=0,0",
        ]

        if not self.headless:
            # Full visible window — no size restrictions
            args.append("--start-maximized")
        else:
            # Headless still needs a virtual display size
            args.extend(["--disable-gpu", "--disable-accelerated-2d-canvas"])

        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            slow_mo=0,          # We control timing ourselves — don't add Playwright's artificial delay
            args=args,
        )
        logger.info("Browser launched")

    async def stop(self) -> None:
        if self._browser:
            for ctx in self._contexts.values():
                try:
                    await ctx.close()
                except Exception:
                    pass
            self._contexts.clear()
            await self._browser.close()
            self._browser = None

        if self._playwright:
            await self._playwright.stop()
            self._playwright = None

    async def get_context(self, platform: str, persist_session: bool = True) -> BrowserContext:
        if platform in self._contexts:
            return self._contexts[platform]

        if not self._browser:
            raise RuntimeError("Browser not started")

        ua = get_random_ua()

        # Use fixed 1366x768 viewport — matches most Indian users, less suspicious
        viewport = {"width": 1366, "height": 768}

        storage_path = self.user_data_dir / f"{platform.lower()}_state.json"

        if persist_session and storage_path.exists():
            logger.info("Restoring saved session for %s", platform)
            ctx = await self._browser.new_context(
                user_agent=ua,
                viewport=viewport,
                storage_state=str(storage_path),
                locale="en-IN",
                timezone_id="Asia/Kolkata",
                geolocation={"latitude": 28.6139, "longitude": 77.2090},  # Delhi
                permissions=["geolocation"],
                color_scheme="light",
                java_script_enabled=True,
            )
        else:
            ctx = await self._browser.new_context(
                user_agent=ua,
                viewport=viewport,
                locale="en-IN",
                timezone_id="Asia/Kolkata",
                geolocation={"latitude": 28.6139, "longitude": 77.2090},
                permissions=["geolocation"],
                color_scheme="light",
                java_script_enabled=True,
            )

        await apply_stealth(ctx)
        ctx.set_default_timeout(30000)
        ctx.set_default_navigation_timeout(45000)

        self._contexts[platform] = ctx
        logger.info("Context created for %s", platform)
        return ctx

    async def save_context_state(self, platform: str) -> None:
        if platform not in self._contexts:
            return
        storage_path = self.user_data_dir / f"{platform.lower()}_state.json"
        await self._contexts[platform].storage_state(path=str(storage_path))
        logger.info("Session saved: %s", storage_path)

    async def new_page(self, platform: str) -> Page:
        ctx = await self.get_context(platform)
        page = await ctx.new_page()
        # Inject page-level helpers
        await page.add_init_script("""
            // Make scrolling visually smooth
            document.documentElement.style.scrollBehavior = 'smooth';
        """)
        return page

    async def screenshot(self, page: Page, filename: str) -> Path:
        path = self.screenshot_dir / filename
        await page.screenshot(path=str(path), full_page=False)
        logger.info("Screenshot: %s", path)
        return path

    async def close_page(self, page: Page) -> None:
        try:
            await page.close()
        except Exception:
            pass

    def is_running(self) -> bool:
        return self._browser is not None
