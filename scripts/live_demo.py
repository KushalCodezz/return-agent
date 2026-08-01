"""
Live visual demo — opens a real visible Chromium browser.
Shows smooth human-like navigation on Amazon India and Flipkart.

Run:
    python scripts/live_demo.py
    python scripts/live_demo.py --platform amazon
    python scripts/live_demo.py --platform flipkart
"""

import asyncio
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.browser.engine import BrowserEngine
from src.browser.stealth import (
    human_move_and_click,
    human_type,
    human_pause,
    smooth_scroll,
    safe_wait_for_selector,
    wait_for_navigation_settle,
    smooth_mouse_move,
)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s]  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("live_demo")


async def demo_amazon(engine: BrowserEngine):
    log.info("=" * 55)
    log.info("  AMAZON INDIA — Live Demo")
    log.info("=" * 55)

    page = await engine.new_page("Amazon")

    # 1. Homepage
    log.info("  Opening amazon.in ...")
    await page.goto("https://www.amazon.in", wait_until="domcontentloaded")
    await wait_for_navigation_settle(page)
    await human_pause(1.5, 2)
    log.info("  ✓ %s", await page.title())

    # 2. Smooth scroll homepage — looks natural
    log.info("  Browsing homepage ...")
    await smooth_scroll(page, "down", 350)
    await human_pause(1, 1.5)
    await smooth_scroll(page, "down", 300)
    await human_pause(0.8, 1.2)
    await smooth_scroll(page, "up", 200)
    await human_pause(0.5, 1)

    # 3. Navigate to Returns & Orders
    log.info("  Navigating to Returns & Orders ...")
    await page.goto(
        "https://www.amazon.in/gp/your-account/order-history",
        wait_until="domcontentloaded"
    )
    await wait_for_navigation_settle(page)
    await human_pause(1.5, 2)

    title = await page.title()
    url = page.url
    log.info("  Current: %s", title)

    if "signin" in url or "sign" in title.lower():
        log.info("  → Login page (no credentials — demo stops here)")
        log.info("  → In real run: agent types email + password automatically")

        # Move mouse smoothly to the email field — visible on screen
        email_el = await page.query_selector('input[name="email"], input[type="text"]')
        if email_el:
            box = await email_el.bounding_box()
            if box:
                tx = box["x"] + box["width"] / 2
                ty = box["y"] + box["height"] / 2
                log.info("  Moving mouse to email field along bezier curve ...")
                await smooth_mouse_move(page, tx, ty)
                await human_pause(1, 1.5)
                log.info("  ✓ Mouse at email field — smooth bezier curve used")
    else:
        log.info("  ✓ On orders page — logged in")
        await smooth_scroll(page, "down", 400)
        await human_pause(1, 1.5)

    # Screenshot
    await page.screenshot(path="screenshots/demo_amazon.png", full_page=False)
    log.info("  📸 screenshots/demo_amazon.png")
    await human_pause(2, 3)
    await engine.close_page(page)
    log.info("  ✓ Amazon demo complete\n")


async def demo_flipkart(engine: BrowserEngine):
    log.info("=" * 55)
    log.info("  FLIPKART — Live Demo")
    log.info("=" * 55)

    page = await engine.new_page("Flipkart")

    # 1. Homepage
    log.info("  Opening flipkart.com ...")
    await page.goto("https://www.flipkart.com", wait_until="domcontentloaded")
    await wait_for_navigation_settle(page)
    await human_pause(1.5, 2)
    log.info("  ✓ %s", await page.title())

    # 2. Dismiss login popup smoothly
    close_el = await page.query_selector('button._2KpZ6l._2doB4z, button:has-text("✕")')
    if close_el:
        log.info("  Dismissing login popup ...")
        box = await close_el.bounding_box()
        if box:
            await smooth_mouse_move(page, box["x"] + box["width"]/2, box["y"] + box["height"]/2)
            await human_pause(0.3, 0.5)
            await page.mouse.click(box["x"] + box["width"]/2, box["y"] + box["height"]/2)
        await human_pause(0.8, 1.2)
        log.info("  ✓ Popup dismissed")

    # 3. Smooth homepage scroll
    log.info("  Browsing homepage ...")
    await smooth_scroll(page, "down", 400)
    await human_pause(0.8, 1.2)
    await smooth_scroll(page, "down", 350)
    await human_pause(0.8, 1.2)
    await smooth_scroll(page, "up", 300)
    await human_pause(0.5, 1)

    # 4. Navigate to My Orders
    log.info("  Navigating to My Orders ...")
    await page.goto("https://www.flipkart.com/my-orders", wait_until="domcontentloaded")
    await wait_for_navigation_settle(page)
    await human_pause(2, 3)

    title = await page.title()
    url = page.url
    log.info("  Current: %s", title[:60])

    if "login" in url.lower():
        log.info("  → Login required — in real run agent enters phone + OTP")

        # Smooth mouse to phone field
        phone_el = await page.query_selector('input[type="text"], input[autocomplete="username"]')
        if phone_el:
            box = await phone_el.bounding_box()
            if box:
                tx = box["x"] + box["width"] / 2
                ty = box["y"] + box["height"] / 2
                log.info("  Moving mouse to phone number field ...")
                await smooth_mouse_move(page, tx, ty)
                await human_pause(1, 1.5)
                log.info("  ✓ Mouse at phone field — smooth and natural")
    else:
        log.info("  ✓ On My Orders page")
        await smooth_scroll(page, "down", 400)
        await human_pause(1, 1.5)

    await page.screenshot(path="screenshots/demo_flipkart.png", full_page=False)
    log.info("  📸 screenshots/demo_flipkart.png")
    await human_pause(2, 3)
    await engine.close_page(page)
    log.info("  ✓ Flipkart demo complete\n")


async def run_demo(platform: str):
    Path("screenshots").mkdir(exist_ok=True)

    engine = BrowserEngine(
        headless=False,
        screenshot_dir=Path("screenshots"),
    )

    log.info("")
    log.info("  Browser opening — watch the screen")
    log.info("  Movements: smooth bezier curves, natural timing")
    log.info("  Scroll: JS smooth scroll (no wheel jumps)")
    log.info("")

    await engine.start()
    try:
        if platform in ("amazon", "both"):
            await demo_amazon(engine)
        if platform in ("flipkart", "both"):
            await demo_flipkart(engine)
    finally:
        log.info("  Closing in 3s ...")
        await asyncio.sleep(3)
        await engine.stop()

    log.info("")
    log.info("  Done. Screenshots saved in screenshots/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=["amazon", "flipkart", "both"], default="both")
    args = parser.parse_args()
    asyncio.run(run_demo(args.platform))
