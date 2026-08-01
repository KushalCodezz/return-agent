"""
One-time login setup script.
Run this ONCE to log in to Amazon and Flipkart and save the session.
After this, main.py will reuse the saved session — no login needed again.

Usage:
    python scripts/setup_login.py                  # both platforms
    python scripts/setup_login.py --platform amazon
    python scripts/setup_login.py --platform flipkart
"""

import asyncio
import argparse
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# Load .env if present
from dotenv import load_dotenv
load_dotenv()

from src.browser.engine import BrowserEngine
from src.browser.stealth import (
    human_type,
    human_move_and_click,
    human_pause,
    safe_wait_for_selector,
    smooth_scroll,
    wait_for_navigation_settle,
    smooth_mouse_move,
    human_click_element,
)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s]  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("setup_login")


async def _ask(prompt: str) -> str:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, lambda: input(prompt).strip())


# ─────────────────────────────────────────────
# AMAZON LOGIN
# ─────────────────────────────────────────────
async def login_amazon(engine: BrowserEngine) -> bool:
    log.info("")
    log.info("━" * 55)
    log.info("  AMAZON LOGIN")
    log.info("━" * 55)

    # Check env first
    email = os.getenv("AMAZON_EMAIL", "")
    password = os.getenv("AMAZON_PASSWORD", "")

    if not email:
        print("\n  Amazon credentials not found in .env")
        email    = await _ask("  Enter Amazon email/mobile: ")
        password = await _ask("  Enter Amazon password: ")

    page = await engine.new_page("Amazon")

    log.info("  Opening Amazon login page ...")
    await page.goto(
        "https://www.amazon.in/gp/your-account/order-history",
        wait_until="domcontentloaded",
        timeout=45000,
    )
    await wait_for_navigation_settle(page)
    await human_pause(1.5, 2)

    url = page.url
    if "signin" not in url and "ap/signin" not in url:
        log.info("  ✓ Already logged in — session is active!")
        await engine.save_context_state("Amazon")
        await engine.close_page(page)
        return True

    # ── Step 1: Email ──
    email_sel = 'input[name="email"], input[type="email"]'
    if not await safe_wait_for_selector(page, email_sel, timeout=8000):
        log.error("  Email input not found")
        await engine.close_page(page)
        return False

    log.info("  Entering email ...")
    await human_type(page, email_sel, email, dry_run=False)
    await human_pause(0.6, 1)

    cont_sel = 'input#continue, input[type="submit"], button:has-text("Continue")'
    if await safe_wait_for_selector(page, cont_sel, timeout=5000):
        await human_move_and_click(page, cont_sel, dry_run=False)
    else:
        await page.keyboard.press("Enter")
    await human_pause(2, 3)
    await wait_for_navigation_settle(page)

    # ── Step 2: Password ──
    pw_sel = 'input[name="password"], input[type="password"]'
    if await safe_wait_for_selector(page, pw_sel, timeout=6000):
        log.info("  Entering password ...")
        await human_type(page, pw_sel, password, dry_run=False)
        await human_pause(0.6, 1)

        signin_sel = 'input#signInSubmit, button:has-text("Sign in"), button[type="submit"]'
        if await safe_wait_for_selector(page, signin_sel, timeout=5000):
            await human_move_and_click(page, signin_sel, dry_run=False)
        else:
            await page.keyboard.press("Enter")
        await human_pause(3, 5)
        await wait_for_navigation_settle(page)

    # ── Step 3: OTP if prompted ──
    otp_sel = 'input[name="otpCode"], input#auth-mfa-otpcode, input[name="code"]'
    if await safe_wait_for_selector(page, otp_sel, timeout=5000):
        print("\n" + "━" * 55)
        print("  AMAZON OTP REQUIRED")
        print(f"  Check your email / SMS for the code")
        print("━" * 55)
        otp = await _ask("  ➜  Enter OTP: ")
        await human_type(page, otp_sel, otp, dry_run=False)
        await human_pause(0.5, 1)
        sub = await page.query_selector('input[type="submit"], button[type="submit"]')
        if sub:
            await human_click_element(page, sub)
        await human_pause(3, 5)
        await wait_for_navigation_settle(page)

    # ── Verify ──
    url = page.url
    title = await page.title()
    log.info("  Post-login page: %s", title[:50])

    if "signin" in url or "ap/signin" in url:
        log.error("  ✗ Login failed — still on sign-in page. Check credentials.")
        await page.screenshot(path="screenshots/amazon_login_failed.png")
        await engine.close_page(page)
        return False

    log.info("  ✓ Amazon login successful!")
    await engine.save_context_state("Amazon")
    log.info("  ✓ Session saved — won't need to log in again")
    await human_pause(1, 2)
    await engine.close_page(page)
    return True


# ─────────────────────────────────────────────
# FLIPKART LOGIN
# ─────────────────────────────────────────────
async def login_flipkart(engine: BrowserEngine) -> bool:
    log.info("")
    log.info("━" * 55)
    log.info("  FLIPKART LOGIN (OTP)")
    log.info("━" * 55)

    phone = os.getenv("FLIPKART_PHONE", "9205359199")
    if not phone:
        phone = await _ask("  Enter Flipkart registered phone number: ")

    page = await engine.new_page("Flipkart")

    log.info("  Opening Flipkart ...")
    await page.goto("https://www.flipkart.com", wait_until="domcontentloaded")
    await wait_for_navigation_settle(page)
    await human_pause(1.5, 2)

    # Dismiss homepage popup
    for close_sel in [
        'button._2KpZ6l._2doB4z',
        'button:has-text("✕")',
        'span:has-text("✕")',
        '[data-testid="modalCloseButton"]',
    ]:
        el = await page.query_selector(close_sel)
        if el:
            await human_click_element(page, el)
            await human_pause(0.5, 1)
            log.info("  Dismissed popup")
            break

    # Check if already logged in
    await page.goto("https://www.flipkart.com/my-orders", wait_until="domcontentloaded")
    await wait_for_navigation_settle(page)
    await human_pause(1.5, 2)

    if "my-orders" in page.url and "login" not in page.url:
        log.info("  ✓ Already logged in to Flipkart!")
        await engine.save_context_state("Flipkart")
        await engine.close_page(page)
        return True

    # Go to login page
    await page.goto("https://www.flipkart.com", wait_until="domcontentloaded")
    await human_pause(1, 1.5)

    # Click Login link in navbar
    login_link = await page.query_selector('a:has-text("Login"), button:has-text("Login")')
    if login_link:
        await human_click_element(page, login_link)
        await human_pause(1.5, 2)
    else:
        # Direct to login page
        await page.goto("https://www.flipkart.com/login", wait_until="domcontentloaded")
        await human_pause(1.5, 2)

    await wait_for_navigation_settle(page)

    # ── Step 1: Mobile number ──
    # Flipkart login modal — find the phone input
    mobile_sel = (
        'input[type="text"][autocomplete="username"], '
        'input[name="loginId"], '
        'input[placeholder*="mobile"], '
        'input[placeholder*="email"]'
    )
    if not await safe_wait_for_selector(page, mobile_sel, timeout=8000):
        # Try clicking inside the login form
        form_input = await page.query_selector('form input[type="text"], form input[type="tel"]')
        if not form_input:
            log.error("  Could not find mobile number input")
            await page.screenshot(path="screenshots/flipkart_login_debug.png")
            await engine.close_page(page)
            return False
        mobile_sel_fallback = True
        await human_click_element(page, form_input)
        await asyncio.sleep(0.3)
        await page.keyboard.type(phone, delay=100)
    else:
        mobile_sel_fallback = False
        log.info("  Entering phone: %s", phone)
        await human_type(page, mobile_sel, phone, dry_run=False)

    await human_pause(0.6, 1)

    # ── Step 2: Request OTP ──
    otp_req_sel = (
        'button:has-text("Request OTP"), '
        'button._2KpZ6l:not(._2doB4z), '
        'button[type="submit"]'
    )
    if await safe_wait_for_selector(page, otp_req_sel, timeout=5000):
        await human_move_and_click(page, otp_req_sel, dry_run=False)
    else:
        await page.keyboard.press("Enter")
    await human_pause(2, 3)

    # ── Step 3: Get OTP from user ──
    print("\n" + "━" * 55)
    print("  FLIPKART OTP SENT")
    print(f"  Phone: {phone}")
    print("  Check your SMS for the 6-digit OTP")
    print("━" * 55)
    otp = await _ask("  ➜  Enter OTP: ")

    if not otp or not otp.isdigit():
        log.error("  Invalid OTP")
        await engine.close_page(page)
        return False

    # ── Step 4: Enter OTP ──
    # Check for individual digit boxes first
    digit_boxes = await page.query_selector_all('input[type="text"][maxlength="1"]')
    if len(digit_boxes) >= len(otp):
        log.info("  Entering OTP digit by digit ...")
        for i, digit in enumerate(otp):
            await human_click_element(page, digit_boxes[i])
            await page.keyboard.type(digit)
            await asyncio.sleep(0.15)
    else:
        otp_field_sel = (
            'input[type="text"][maxlength="6"], '
            'input[autocomplete="one-time-code"], '
            'input[name="otp"]'
        )
        if await safe_wait_for_selector(page, otp_field_sel, timeout=5000):
            log.info("  Entering OTP in single field ...")
            await human_type(page, otp_field_sel, otp, dry_run=False)
        else:
            # Type into whatever is focused
            await page.keyboard.type(otp, delay=120)

    await human_pause(0.6, 1)

    # ── Step 5: Verify ──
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

    # ── Verify success ──
    url = page.url
    title = await page.title()
    log.info("  Post-login page: %s", title[:50])

    if "login" in url.lower():
        log.error("  ✗ Login failed — still on login page. OTP may be wrong.")
        await page.screenshot(path="screenshots/flipkart_login_failed.png")
        await engine.close_page(page)
        return False

    log.info("  ✓ Flipkart login successful!")
    await engine.save_context_state("Flipkart")
    log.info("  ✓ Session saved — won't need to log in again")
    await human_pause(1, 2)
    await engine.close_page(page)
    return True


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
async def main(platform: str):
    Path("screenshots").mkdir(exist_ok=True)
    Path("browser_data").mkdir(exist_ok=True)

    engine = BrowserEngine(
        headless=False,
        user_data_dir=Path("browser_data"),
        screenshot_dir=Path("screenshots"),
    )
    await engine.start()

    results = {}
    try:
        if platform in ("amazon", "both"):
            results["amazon"] = await login_amazon(engine)

        if platform in ("flipkart", "both"):
            results["flipkart"] = await login_flipkart(engine)
    finally:
        await asyncio.sleep(2)
        await engine.stop()

    print("\n" + "━" * 55)
    print("  LOGIN SETUP COMPLETE")
    print("━" * 55)
    for p, ok in results.items():
        icon = "✓" if ok else "✗"
        print(f"  {icon}  {p.capitalize()}: {'Session saved' if ok else 'FAILED'}")
    print()

    if all(results.values()):
        print("  You can now run the agent:")
        print("  python main.py --excel data/returns.xlsx")
    else:
        print("  Fix the failed login above then re-run this script.")
    print("━" * 55)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="One-time login setup for return agent")
    parser.add_argument(
        "--platform",
        choices=["amazon", "flipkart", "both"],
        default="both",
        help="Which platform to log in to",
    )
    args = parser.parse_args()
    asyncio.run(main(args.platform))
