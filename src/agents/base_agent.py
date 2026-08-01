"""
Base class all platform agents inherit from.
Defines the contract: process_task() is the single entry point.
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from playwright.async_api import Page

from src.browser.engine import BrowserEngine
from src.browser.stealth import human_pause, safe_wait_for_selector, wait_for_navigation_settle
from src.models.return_task import ReturnTask

logger = logging.getLogger(__name__)


class BasePlatformAgent(ABC):
    """
    Abstract base for Amazon, Flipkart, etc.
    Subclasses implement:
      - ensure_logged_in(page)
      - execute_return(page, task, dry_run)
    """

    PLATFORM_NAME: str = "Unknown"
    MAX_RETRIES: int = 2

    def __init__(self, engine: BrowserEngine, dry_run: bool = False):
        self.engine = engine
        self.dry_run = dry_run
        self.logger = logging.getLogger(f"agent.{self.PLATFORM_NAME.lower()}")

    async def process_task(self, task: ReturnTask) -> ReturnTask:
        """
        Main entry point called by the orchestrator.
        Opens a page, ensures login, runs the return flow, captures results.
        Retries on transient errors up to MAX_RETRIES.
        Login is handled inside ensure_logged_in — if credentials are needed,
        the agent prompts the user inline and continues. It never stops.
        """
        attempt = 0
        last_exc: Optional[Exception] = None

        while attempt <= self.MAX_RETRIES:
            page = await self.engine.new_page(self.PLATFORM_NAME)
            try:
                self.logger.info(
                    "[%s] Processing task: order=%s sku=%s attempt=%d",
                    self.PLATFORM_NAME, task.order_id, task.sku, attempt + 1,
                )

                await self.ensure_logged_in(page)
                await self.execute_return(page, task)
                await self.engine.save_context_state(self.PLATFORM_NAME)
                return task

            except Exception as exc:
                last_exc = exc
                screenshot_name = (
                    f"error_{self.PLATFORM_NAME}_{task.order_id}_{task.sku}_attempt{attempt+1}.png"
                )
                try:
                    path = await self.engine.screenshot(page, screenshot_name)
                    task.screenshot_path = str(path)
                except Exception:
                    pass

                self.logger.warning(
                    "[%s] Attempt %d failed for %s/%s: %s",
                    self.PLATFORM_NAME, attempt + 1, task.order_id, task.sku, exc,
                )

                # Don't retry non-retryable errors
                from src.errors.exceptions import (
                    OutOfWindowError, CaptchaBlockedError,
                    ItemNotFoundError, ReturnAlreadyExistsError,
                )
                if isinstance(exc, (OutOfWindowError, ItemNotFoundError, ReturnAlreadyExistsError)):
                    break  # no point retrying

                if isinstance(exc, CaptchaBlockedError):
                    self.logger.error("CAPTCHA block — clearing context and aborting")
                    break

                attempt += 1
                if attempt <= self.MAX_RETRIES:
                    wait = 5 * attempt
                    self.logger.info("Waiting %ds before retry...", wait)
                    await asyncio.sleep(wait)

            finally:
                await self.engine.close_page(page)

        # All attempts exhausted — propagate the last exception up to orchestrator
        if last_exc:
            raise last_exc
        return task

    @abstractmethod
    async def ensure_logged_in(self, page: Page) -> None:
        """Navigate to platform and confirm/establish a logged-in session."""
        ...

    @abstractmethod
    async def execute_return(self, page: Page, task: ReturnTask) -> None:
        """Run the full return flow for a single line item."""
        ...

    async def _check_for_captcha(self, page: Page) -> None:
        """Scan page for common CAPTCHA indicators and raise if found."""
        from src.errors.exceptions import CaptchaBlockedError

        captcha_signals = [
            'input[id*="captcha"]',
            'form[action*="captcha"]',
            'img[src*="captcha"]',
            'div[class*="captcha"]',
            "#captchacharacters",
        ]
        for sel in captcha_signals:
            el = await page.query_selector(sel)
            if el:
                self.logger.error("CAPTCHA element found: %s", sel)
                raise CaptchaBlockedError()

        title = await page.title()
        if "robot" in title.lower() or "captcha" in title.lower():
            raise CaptchaBlockedError()
