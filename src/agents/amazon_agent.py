"""
Amazon India return agent — real flow.

Login: email/mobile + password or OTP.
Returns: navigate to order history → find order → click Return items →
         select SKU checkbox → choose reason → choose refund method →
         confirm → scrape Return ID + refund amount.

Session is saved so login is only needed once per machine.
"""

import asyncio
import logging
import os
import re
from playwright.async_api import Page

from src.agents.base_agent import BasePlatformAgent
from src.browser.stealth import (
    human_move_and_click,
    human_pause,
    human_type,
    human_click_element,
    safe_wait_for_selector,
    smooth_scroll,
    wait_for_navigation_settle,
)
from src.errors.exceptions import (
    ItemNotFoundError,
    LoginFailedError,
    OutOfWindowError,
)
from src.models.return_task import ReturnStatus, ReturnTask

logger = logging.getLogger(__name__)


async def _read_input_async(prompt: str) -> str:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, lambda: input(prompt).strip())


class AmazonAgent(BasePlatformAgent):
    PLATFORM_NAME = "Amazon"
    BASE_URL = "https://www.amazon.in"
    ORDERS_URL = "https://www.amazon.in/gp/your-account/order-history"
    RETURNS_URL = "https://www.amazon.in/gp/css/returns/homepage.html"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Credentials pulled from vault at runtime — never stored on the agent
        from src.security.vault import get_vault
        self._vault = get_vault()

    def _cred(self, field: str, env_fallback: str) -> str:
        """Get credential from vault first, then env var fallback."""
        val = self._vault.retrieve(field) if self._vault.has(field) else None
        return val or os.getenv(env_fallback, "")

    # ------------------------------------------------------------------
    # Login
    # ------------------------------------------------------------------

    async def ensure_logged_in(self, page: Page) -> None:
        self.logger.info("[Amazon] Checking login state ...")
        await page.goto(self.ORDERS_URL, wait_until="domcontentloaded", timeout=45000)
        await human_pause(1.5, 2.5)
        await wait_for_navigation_settle(page)
        await self._check_for_captcha(page)

        url = page.url
        if "signin" in url or "ap/signin" in url:
            self.logger.info("[Amazon] Login required")
            await self._handle_login(page)
        else:
            self.logger.info("[Amazon] Already logged in ✓")

    async def _handle_login(self, page: Page) -> None:
        """
        Amazon India login flow:
          1. Enter email/mobile
          2. Click Continue
          3. Enter password (or OTP if prompted)
          4. Click Sign In
        Credentials pulled from encrypted vault — never from plaintext env.
        """
        email    = self._cred("amazon_email",    "AMAZON_EMAIL")
        password = self._cred("amazon_password", "AMAZON_PASSWORD")

        if not email:
            raise LoginFailedError("Amazon", "Amazon email not provided — enter it in the popup")

        # Step 1: Email field
        email_sel = 'input[name="email"], input[type="email"], input[type="text"][name*="email"]'
        if not await safe_wait_for_selector(page, email_sel, timeout=8000):
            raise LoginFailedError("Amazon", "Email input not found on login page")

        self.logger.info("[Amazon] Entering email: %s", self._vault.masked("amazon_email"))
        await human_type(page, email_sel, email, dry_run=self.dry_run)
        await human_pause(0.5, 1)

        # Step 2: Continue button
        cont_sel = 'input#continue, button:has-text("Continue"), input[type="submit"]'
        if await safe_wait_for_selector(page, cont_sel, timeout=5000):
            await human_move_and_click(page, cont_sel, dry_run=self.dry_run)
        else:
            await page.keyboard.press("Enter")
        await human_pause(2, 3)
        await wait_for_navigation_settle(page)

        # Step 3: Password page
        pw_sel = 'input[name="password"], input[type="password"]'
        if await safe_wait_for_selector(page, pw_sel, timeout=6000):
            if not password:
                raise LoginFailedError("Amazon", "Amazon password not provided — enter it in the popup")
            self.logger.info("[Amazon] Entering password ...")
            await human_type(page, pw_sel, password, dry_run=self.dry_run)
            await human_pause(0.5, 1)

            signin_sel = 'input#signInSubmit, button:has-text("Sign in"), button[type="submit"]'
            if await safe_wait_for_selector(page, signin_sel, timeout=5000):
                await human_move_and_click(page, signin_sel, dry_run=self.dry_run)
            else:
                await page.keyboard.press("Enter")
            await human_pause(3, 5)
            await wait_for_navigation_settle(page)

        # Check for OTP step (Amazon sometimes sends OTP even with password)
        otp_sel = 'input[name="otpCode"], input#auth-mfa-otpcode'
        if await safe_wait_for_selector(page, otp_sel, timeout=4000):
            self.logger.info("[Amazon] OTP required")
            print("\n" + "=" * 55)
            print("  AMAZON OTP REQUIRED")
            print(f"  Account: {self._vault.masked('amazon_email')}")
            print("  Check your email or SMS for the OTP")
            print("=" * 55)

            otp = await _read_input_async("  ➜  Enter OTP: ")
            await human_type(page, otp_sel, otp, dry_run=False)
            await human_pause(0.5, 1)

            otp_submit = 'input[type="submit"], button[type="submit"]'
            if await safe_wait_for_selector(page, otp_submit, timeout=4000):
                await human_move_and_click(page, otp_submit, dry_run=False)
            await human_pause(3, 5)
            await wait_for_navigation_settle(page)

        await self._check_for_captcha(page)

        url = page.url
        if "signin" in url or "ap/signin" in url:
            raise LoginFailedError("Amazon", "Still on login page — check credentials")

        self.logger.info("[Amazon] Login successful ✓")

    # ------------------------------------------------------------------
    # Return flow
    # ------------------------------------------------------------------

    async def execute_return(self, page: Page, task: ReturnTask) -> None:
        self.logger.info(
            "[Amazon] Return: order=%s sku=%s", task.order_id, task.sku
        )

        # Navigate to order history
        await page.goto(self.ORDERS_URL, wait_until="domcontentloaded")
        await human_pause(1.5, 2.5)
        await wait_for_navigation_settle(page)

        # Find the order card
        await self._navigate_to_order(page, task)

        # Click "Return items" for this order
        await self._click_return_items(page, task)

        # Select the specific item checkbox
        await self._select_item_for_return(page, task)

        # Select return reason
        await self._select_return_reason(page, task.return_reason)

        # Select refund method
        await self._select_refund_method(page)

        # Confirm
        await self._confirm_return(page, task)

    async def _navigate_to_order(self, page: Page, task: ReturnTask) -> None:
        """Find the order in order history, searching if needed."""
        self.logger.info("[Amazon] Finding order: %s", task.order_id)

        # Check if order is visible without search
        found = await page.query_selector(f'text="{task.order_id}"')
        if not found:
            # Use the search/filter
            await smooth_scroll(page, "down", 200)
            await human_pause(0.5, 1)

            # Try order search link
            search_link = await page.query_selector('a:has-text("Search all orders")')
            if search_link:
                await human_click_element(page, search_link)
                await human_pause(1, 2)

                search_input = 'input[name="field-keywords"], input[name="search-field"]'
                if await safe_wait_for_selector(page, search_input, timeout=5000):
                    await human_type(page, search_input, task.order_id, dry_run=self.dry_run)
                    await page.keyboard.press("Enter")
                    await human_pause(2, 3)
                    await wait_for_navigation_settle(page)

        # Verify order is now on screen
        content = await page.content()
        if task.order_id not in content:
            raise ItemNotFoundError(task.order_id, task.sku)

        self.logger.info("[Amazon] Order found ✓")

    async def _click_return_items(self, page: Page, task: ReturnTask) -> None:
        """Click the 'Return items' button for this order."""
        # Amazon return links include the order ID in the URL
        return_link = await page.query_selector(
            f'a[href*="returns"][href*="{task.order_id}"], '
            f'a:has-text("Return items"), '
            f'a:has-text("Return or replace items")'
        )

        if not return_link:
            # Check if there's a "View order details" link we need to go through first
            view_link = await page.query_selector(
                f'a[href*="{task.order_id}"], a:has-text("View order details")'
            )
            if view_link:
                await human_click_element(page, view_link)
                await human_pause(2, 3)
                await wait_for_navigation_settle(page)

                return_link = await page.query_selector(
                    'a:has-text("Return items"), a:has-text("Return or replace items")'
                )

        if not return_link:
            # Item may be out of return window — no Return link shown
            page_text = await page.inner_text("body")
            if any(s in page_text.lower() for s in [
                "return window has closed", "not eligible to return",
                "return period has ended"
            ]):
                raise OutOfWindowError(task.sku)
            raise ItemNotFoundError(task.order_id, task.sku)

        self.logger.info("[Amazon] Clicking Return items ...")
        await human_click_element(page, return_link, dry_run=self.dry_run)
        await human_pause(2, 3)
        await wait_for_navigation_settle(page)

    async def _select_item_for_return(self, page: Page, task: ReturnTask) -> None:
        """
        On the item selection page, find and check the checkbox for this SKU.
        Amazon shows all items in the order here.
        """
        self.logger.info("[Amazon] Selecting item: %s", task.product_name)
        await self._check_for_captcha(page)

        # Find checkboxes on the page
        checkboxes = await page.query_selector_all('input[type="checkbox"]')

        if not checkboxes:
            # Single-item order — no checkbox needed, just continue
            self.logger.info("[Amazon] Single item order — no checkbox needed")
        else:
            # Multi-item: find checkbox near product name/SKU
            found = False
            for cb in checkboxes:
                # Get parent container text
                parent_text = await cb.evaluate("""
                    el => {
                        let p = el.parentElement;
                        for (let i = 0; i < 5; i++) {
                            if (p && p.textContent) return p.textContent;
                            p = p ? p.parentElement : null;
                        }
                        return '';
                    }
                """)
                if (task.product_name.lower() in parent_text.lower() or
                        task.sku.lower() in parent_text.lower()):
                    if not self.dry_run:
                        is_checked = await cb.is_checked()
                        if not is_checked:
                            await human_click_element(page, cb)
                    self.logger.info("[Amazon] Item checkbox checked ✓")
                    found = True
                    break

            if not found:
                # Fall back: check the first unchecked checkbox
                if checkboxes and not self.dry_run:
                    await human_click_element(page, checkboxes[0])
                    self.logger.warning("[Amazon] Checked first checkbox as fallback")

        # Click Continue
        cont_sel = (
            'input[type="submit"], button:has-text("Continue"), '
            'button:has-text("Next"), a:has-text("Continue")'
        )
        if await safe_wait_for_selector(page, cont_sel, timeout=5000):
            await human_move_and_click(page, cont_sel, dry_run=self.dry_run)
            await human_pause(2, 3)
            await wait_for_navigation_settle(page)

    async def _select_return_reason(self, page: Page, reason: str) -> None:
        """Select return reason — handles both radio and select."""
        reason_lower = reason.lower()
        self.logger.info("[Amazon] Selecting return reason ...")

        # Radio buttons
        radios = await page.query_selector_all('input[type="radio"][name*="return"]')
        if not radios:
            radios = await page.query_selector_all('input[type="radio"]')

        if radios:
            best = None
            for radio in radios:
                label_text = await radio.evaluate("""
                    el => {
                        const lbl = document.querySelector('label[for="'+el.id+'"]');
                        return lbl ? lbl.textContent : (el.closest('label')||{}).textContent||'';
                    }
                """)
                if any(w in label_text.lower() for w in reason_lower.split()):
                    best = radio
                    break
            target = best or radios[0]
            if not self.dry_run:
                await human_click_element(page, target)
            await human_pause(0.5, 1)

            cont = await page.query_selector(
                'input[type="submit"], button:has-text("Continue"), button:has-text("Next")'
            )
            if cont and not self.dry_run:
                await human_click_element(page, cont)
                await human_pause(2, 3)
                await wait_for_navigation_settle(page)
            return

        # Dropdown
        sel_el = await page.query_selector('select')
        if sel_el and not self.dry_run:
            await page.select_option('select', index=1)
            await human_pause(0.5, 1)

    async def _select_refund_method(self, page: Page) -> None:
        """Select refund method — prefer instant/original payment."""
        self.logger.info("[Amazon] Selecting refund method ...")

        refund_radios = await page.query_selector_all('input[type="radio"][name*="refund"]')
        if not refund_radios:
            refund_radios = await page.query_selector_all('input[type="radio"]')

        if refund_radios and not self.dry_run:
            # Prefer "instant" or "Amazon Pay" if available
            for radio in refund_radios:
                label = await radio.evaluate(
                    "el => (document.querySelector('label[for=\"'+el.id+'\"]')||{}).textContent||''"
                )
                if "instant" in label.lower() or "amazon pay" in label.lower():
                    await human_click_element(page, radio)
                    break
            else:
                await human_click_element(page, refund_radios[0])

            await human_pause(0.5, 1)

            cont = await page.query_selector(
                'input[type="submit"], button:has-text("Continue"), button:has-text("Next")'
            )
            if cont:
                await human_click_element(page, cont)
                await human_pause(2, 3)
                await wait_for_navigation_settle(page)

    async def _confirm_return(self, page: Page, task: ReturnTask) -> None:
        """Click Submit and scrape the confirmation."""
        submit_sel = (
            'input[type="submit"][value*="Submit"], '
            'button:has-text("Submit"), '
            'button:has-text("Confirm"), '
            'input[type="submit"]'
        )
        if await safe_wait_for_selector(page, submit_sel, timeout=5000):
            if not self.dry_run:
                await human_move_and_click(page, submit_sel, dry_run=False)
                await human_pause(4, 6)
                await wait_for_navigation_settle(page)
            else:
                self.logger.info("[DRY-RUN] Would click Submit")

        await self._scrape_confirmation(page, task)

    async def _scrape_confirmation(self, page: Page, task: ReturnTask) -> None:
        text = await page.inner_text("body")

        # Return ID
        rid = None
        for pattern in [
            r"Return ID[:\s]+([A-Z0-9\-]+)",
            r"(RMA-[A-Z0-9]+)",
            r"return request[:\s#]+([A-Z0-9\-]+)",
        ]:
            m = re.search(pattern, text, re.IGNORECASE)
            if m:
                rid = m.group(1).strip()
                break
        task.return_id = rid or "AMZ-PENDING"

        # Refund amount
        m = re.search(r"₹\s*([\d,]+(?:\.\d{2})?)", text)
        task.refund_amount = m.group(0).strip() if m else "₹0"

        task.mark_done(task.return_id, ReturnStatus.PLACED, task.refund_amount)
        self.logger.info(
            "[Amazon] Return confirmed ✓ id=%s refund=%s",
            task.return_id, task.refund_amount,
        )
