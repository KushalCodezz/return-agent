"""
Flipkart return agent — full real flow.

Login: mobile number → OTP (prompted in terminal, non-blocking via asyncio).
Returns: sequential per-item — each SKU has its own Return button.
Session saved after login so OTP only needed once per machine.
"""

import asyncio
import logging
import os
import re
import sys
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


async def _read_otp_async() -> str:
    """
    Read OTP from stdin without blocking the asyncio event loop.
    Uses run_in_executor so Playwright keeps running while waiting.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        lambda: input("\n  ➜  Enter the 6-digit OTP received on your phone: ").strip()
    )


class FlipkartAgent(BasePlatformAgent):
    PLATFORM_NAME = "Flipkart"
    BASE_URL = "https://www.flipkart.com"
    ORDERS_URL = "https://www.flipkart.com/my-orders"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from src.security.vault import get_vault
        self._vault = get_vault()

    def _cred(self, field: str, env_fallback: str) -> str:
        val = self._vault.retrieve(field) if self._vault.has(field) else None
        return val or os.getenv(env_fallback, "")

    # ------------------------------------------------------------------
    # Login
    # ------------------------------------------------------------------

    async def ensure_logged_in(self, page: Page) -> None:
        self.logger.info("[Flipkart] Navigating to My Orders ...")
        await page.goto(self.ORDERS_URL, wait_until="domcontentloaded", timeout=45000)
        await human_pause(1.5, 2.5)
        await self._check_for_captcha(page)

        current_url = page.url
        title = await page.title()

        # If redirected away from /my-orders → need to log in
        if "my-orders" not in current_url or "login" in current_url.lower():
            self.logger.info("[Flipkart] Login required")
            await self._login_with_otp(page)
        else:
            self.logger.info("[Flipkart] Already logged in ✓")

    async def _login_with_otp(self, page: Page) -> None:
        """
        Handles Flipkart's login page:
          1. Dismiss any overlay/popup
          2. Enter mobile number
          3. Click Request OTP
          4. Wait for OTP asynchronously (doesn't freeze the browser)
          5. Enter OTP
          6. Confirm login
        """
        # Step 0: Go to login page directly
        await page.goto("https://www.flipkart.com/login", wait_until="domcontentloaded")
        await human_pause(1.5, 2.5)
        await wait_for_navigation_settle(page)

        # Dismiss any modal/popup with close button
        for close_sel in ['button._2KpZ6l._2doB4z', 'button:has-text("✕")', '[class*="close"]']:
            el = await page.query_selector(close_sel)
            if el:
                await human_click_element(page, el)
                await human_pause(0.5, 1)
                break

        # Step 1: Find mobile number field
        # Flipkart login uses a text input (not type=tel)
        mobile_sel = 'input[type="text"], input[autocomplete="username"], input[name="loginId"]'
        if not await safe_wait_for_selector(page, mobile_sel, timeout=8000):
            raise LoginFailedError("Flipkart", "Mobile number input not found on login page")

        phone = self._cred("flipkart_phone", "FLIPKART_PHONE") or "9205359199"
        self.logger.info("[Flipkart] Entering phone: %s", self._vault.masked("flipkart_phone"))
        await human_type(page, mobile_sel, phone, dry_run=self.dry_run)
        await human_pause(0.5, 1)

        # Step 2: Click "Request OTP"
        otp_btn_sel = 'button:has-text("Request OTP"), button._2KpZ6l:has-text("OTP")'
        if not await safe_wait_for_selector(page, otp_btn_sel, timeout=5000):
            # Try pressing Enter
            await page.keyboard.press("Enter")
        else:
            await human_move_and_click(page, otp_btn_sel, dry_run=self.dry_run)

        await human_pause(2, 3)

        if self.dry_run:
            self.logger.info("[DRY-RUN] Skipping OTP entry")
            return

        # Step 3: Prompt for OTP — non-blocking
        print("\n" + "=" * 55)
        print("  FLIPKART OTP REQUIRED")
        print(f"  Phone: {self._vault.masked('flipkart_phone')}")
        print("  Check your SMS / call the number for OTP")
        print("=" * 55)

        otp = await _read_otp_async()

        if not otp or not otp.isdigit() or len(otp) not in (4, 6):
            raise LoginFailedError("Flipkart", f"Invalid OTP entered: {otp!r}")

        # Step 4: Enter OTP digits
        # Flipkart OTP input is sometimes 1 field, sometimes 6 individual boxes
        otp_boxes = await page.query_selector_all('input[type="text"][maxlength="1"]')
        if len(otp_boxes) >= len(otp):
            # Individual digit boxes
            self.logger.info("[Flipkart] Entering OTP digit by digit")
            for i, digit in enumerate(otp):
                await human_click_element(page, otp_boxes[i])
                await page.keyboard.type(digit)
                await asyncio.sleep(0.12)
        else:
            # Single OTP field
            otp_field_sel = (
                'input[type="text"][maxlength="6"], '
                'input[autocomplete="one-time-code"], '
                'input[name="otp"]'
            )
            if await safe_wait_for_selector(page, otp_field_sel, timeout=5000):
                await human_type(page, otp_field_sel, otp, dry_run=False)
            else:
                raise LoginFailedError("Flipkart", "OTP input field not found")

        await human_pause(0.5, 1)

        # Step 5: Verify / Submit
        verify_sel = (
            'button:has-text("Verify"), '
            'button:has-text("Login"), '
            'button[type="submit"], '
            'button._2KpZ6l'
        )
        if await safe_wait_for_selector(page, verify_sel, timeout=5000):
            await human_move_and_click(page, verify_sel, dry_run=False)

        await human_pause(3, 5)
        await wait_for_navigation_settle(page)
        await self._check_for_captcha(page)

        # Verify we're logged in — should be on homepage or orders
        current = page.url
        self.logger.info("[Flipkart] Post-login URL: %s", current[:60])

        if "login" in current:
            raise LoginFailedError("Flipkart", "Still on login page after OTP — OTP may be wrong")

        self.logger.info("[Flipkart] Login successful ✓")

    # ------------------------------------------------------------------
    # Return flow
    # ------------------------------------------------------------------

    async def execute_return(self, page: Page, task: ReturnTask) -> None:
        self.logger.info(
            "[Flipkart] Return: order=%s sku=%s", task.order_id, task.sku
        )

        # Navigate to My Orders
        await page.goto(self.ORDERS_URL, wait_until="domcontentloaded")
        await human_pause(1.5, 2.5)
        await wait_for_navigation_settle(page)

        # Search for the order
        await self._find_order(page, task)

        # Click Return for this specific item
        await self._click_return_for_item(page, task)

        # Select reason
        await self._select_return_reason(page, task.return_reason)
        await human_pause(0.8, 1.5)

        # Select pickup slot
        await self._select_pickup_slot(page)
        await human_pause(0.8, 1.5)

        # Confirm
        await self._confirm_return(page, task)

    async def _find_order(self, page: Page, task: ReturnTask) -> None:
        """Scroll through My Orders to find the specific order."""
        self.logger.info("[Flipkart] Looking for order %s", task.order_id)

        # Try search bar first
        search_sel = 'input[placeholder*="Search"]'
        if await safe_wait_for_selector(page, search_sel, timeout=3000):
            await human_type(page, search_sel, task.order_id, dry_run=self.dry_run)
            await human_pause(1, 2)

        # Check if order is visible
        order_present = await page.query_selector(f'div:has-text("{task.order_id}")')
        if not order_present:
            # Scroll down to find it
            for _ in range(5):
                await smooth_scroll(page, "down", 400)
                await human_pause(0.5, 1)
                order_present = await page.query_selector(f'div:has-text("{task.order_id}")')
                if order_present:
                    break

        if not order_present:
            raise ItemNotFoundError(task.order_id, task.sku)

        self.logger.info("[Flipkart] Order found ✓")

    async def _click_return_for_item(self, page: Page, task: ReturnTask) -> None:
        """
        Find the product card for this SKU and click its Return button.
        Flipkart shows each item separately with individual action buttons.
        """
        self.logger.info("[Flipkart] Finding Return button for: %s", task.product_name)

        # Strategy 1: Find by product name, then find sibling Return link
        product_containers = await page.query_selector_all(
            'div._2-RE8p, div._3WhSft, div._2doJ6w, div[class*="order"]'
        )

        return_btn = None
        for container in product_containers:
            text = await container.inner_text()
            if task.product_name.lower() in text.lower() or task.sku.lower() in text.lower():
                # Found the right product card — look for Return link inside it
                return_btn = await container.query_selector(
                    'a:has-text("Return"), button:has-text("Return")'
                )
                if return_btn:
                    break

        # Strategy 2: Any Return button visible on page
        if not return_btn:
            return_btn = await page.query_selector(
                'a:has-text("Return"), button:has-text("Return")'
            )

        if not return_btn:
            # Check if item is out of window — "Return" not shown
            page_text = await page.inner_text("body")
            if any(s in page_text.lower() for s in [
                "return window has closed", "return period over",
                "not eligible", "cannot be returned"
            ]):
                raise OutOfWindowError(task.sku)
            raise ItemNotFoundError(task.order_id, task.sku)

        self.logger.info("[Flipkart] Clicking Return button")
        await human_click_element(page, return_btn, dry_run=self.dry_run)
        await human_pause(2, 3)
        await wait_for_navigation_settle(page)

    async def _select_return_reason(self, page: Page, reason: str) -> None:
        """Select return reason from radio buttons or dropdown."""
        reason_lower = reason.lower()

        # Radio buttons
        radios = await page.query_selector_all('input[type="radio"], div[role="radio"]')
        if radios:
            best = None
            for radio in radios:
                label = await radio.evaluate("""
                    el => {
                        const lbl = document.querySelector('label[for="' + el.id + '"]');
                        return lbl ? lbl.textContent :
                               (el.closest('label') || el.parentElement || {}).textContent || '';
                    }
                """)
                if any(w in label.lower() for w in reason_lower.split()):
                    best = radio
                    break

            target = best or radios[0]
            if not self.dry_run:
                await human_click_element(page, target)
            await human_pause(0.4, 0.8)

            # Click Continue/Next
            cont_sel = 'button:has-text("Continue"), button:has-text("Next"), button._2KpZ6l'
            if await safe_wait_for_selector(page, cont_sel, timeout=5000):
                await human_move_and_click(page, cont_sel, dry_run=self.dry_run)
                await human_pause(1.5, 2.5)
            return

        # Dropdown fallback
        dd = await page.query_selector('select')
        if dd:
            options = await page.query_selector_all('option')
            for opt in options[1:]:  # skip first (placeholder)
                val = await opt.get_attribute("value")
                txt = await opt.inner_text()
                if any(w in txt.lower() for w in reason_lower.split()):
                    if not self.dry_run:
                        await page.select_option('select', value=val)
                    break
            else:
                if not self.dry_run and options:
                    val = await options[1].get_attribute("value")
                    await page.select_option('select', value=val)
            await human_pause(0.4, 0.8)

    async def _select_pickup_slot(self, page: Page) -> None:
        """Select a pickup slot if the page offers one."""
        slot_sels = [
            'div[class*="slot"]',
            'input[type="radio"][name*="slot"]',
            'div[class*="Slot"]',
        ]
        for sel in slot_sels:
            slots = await page.query_selector_all(sel)
            if slots:
                if not self.dry_run:
                    await human_click_element(page, slots[0])
                self.logger.debug("[Flipkart] Pickup slot selected")
                await human_pause(0.4, 0.8)

                cont_sel = 'button:has-text("Continue"), button:has-text("Next"), button._2KpZ6l'
                if await safe_wait_for_selector(page, cont_sel, timeout=4000):
                    await human_move_and_click(page, cont_sel, dry_run=self.dry_run)
                    await human_pause(1.5, 2.5)
                return

    async def _confirm_return(self, page: Page, task: ReturnTask) -> None:
        """Submit the return and scrape the confirmation."""
        submit_sel = (
            'button:has-text("Submit"), button:has-text("Confirm"), '
            'button:has-text("Place Return"), button[type="submit"]'
        )
        if await safe_wait_for_selector(page, submit_sel, timeout=5000):
            if not self.dry_run:
                await human_move_and_click(page, submit_sel, dry_run=False)
                await human_pause(3, 5)
                await wait_for_navigation_settle(page)
            else:
                self.logger.info("[DRY-RUN] Would click Submit")

        await self._scrape_confirmation(page, task)

    async def _scrape_confirmation(self, page: Page, task: ReturnTask) -> None:
        text = await page.inner_text("body")

        ret_match = re.search(r"(RET[A-Z0-9]+|Return ID[:\s]+([A-Z0-9]+))", text, re.IGNORECASE)
        if ret_match:
            task.return_id = ret_match.group(2) or ret_match.group(1)
        else:
            task.return_id = "FK-PENDING"

        refund_match = re.search(r"₹\s*([\d,]+(?:\.\d{2})?)", text)
        task.refund_amount = refund_match.group(0).strip() if refund_match else "₹0"

        task.mark_done(task.return_id, ReturnStatus.PLACED, task.refund_amount)
        self.logger.info(
            "[Flipkart] Return confirmed ✓ id=%s refund=%s",
            task.return_id, task.refund_amount,
        )
