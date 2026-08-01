"""
Stealth layer + human-like interaction helpers.

Movement fixes:
  - Mouse path uses 60 steps (was 25) → visually smooth curve
  - Per-step sleep is 4-8ms (tighter band) → fluid motion, not jerky
  - Scroll uses JS window.scrollBy with smooth behaviour → no wheel jumps
  - Typing uses page.keyboard.type with tight delay band → natural rhythm
  - All asyncio.sleep calls use precise small values, not wide random ranges
"""

import asyncio
import random
import logging
from typing import Tuple, List

from playwright.async_api import Page, BrowserContext

logger = logging.getLogger(__name__)

_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.6367.208 Safari/537.36",
]


def get_random_ua() -> str:
    return random.choice(_USER_AGENTS)


def get_random_viewport() -> dict:
    return {"width": 1366, "height": 768}


_STEALTH_INIT_SCRIPT = """
() => {
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });

    Object.defineProperty(navigator, 'plugins', {
        get: () => {
            const arr = [
                { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format' },
                { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '' },
                { name: 'Native Client', filename: 'internal-nacl-plugin', description: '' }
            ];
            arr.__proto__ = PluginArray.prototype;
            return arr;
        }
    });

    Object.defineProperty(navigator, 'languages', { get: () => ['en-IN', 'en-US', 'en'] });
    Object.defineProperty(navigator, 'platform',  { get: () => 'Win32' });
    Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 8 });

    if (!window.chrome) {
        window.chrome = { runtime: {}, loadTimes: function(){}, csi: function(){}, app: {} };
    }

    const origQuery = window.navigator.permissions.query;
    window.navigator.permissions.query = (p) =>
        p.name === 'notifications'
            ? Promise.resolve({ state: Notification.permission })
            : origQuery(p);

    const getParam = WebGLRenderingContext.prototype.getParameter;
    WebGLRenderingContext.prototype.getParameter = function(p) {
        if (p === 37445) return 'Intel Inc.';
        if (p === 37446) return 'Intel Iris OpenGL Engine';
        return getParam.call(this, p);
    };
}
"""


async def apply_stealth(context: BrowserContext) -> None:
    await context.add_init_script(_STEALTH_INIT_SCRIPT)


# ---------------------------------------------------------------------------
# Smooth mouse movement
# ---------------------------------------------------------------------------

def _cubic_bezier_path(
    start: Tuple[float, float],
    end: Tuple[float, float],
    steps: int = 60,
) -> List[Tuple[float, float]]:
    """
    Generate a smooth cubic bezier path.
    60 steps at ~5ms each = ~300ms total movement — visually smooth.
    Control points are subtle offsets so the curve looks natural.
    """
    sx, sy = start
    ex, ey = end

    # Mid-arc control points — gentle curve, not wild swings
    dx = ex - sx
    dy = ey - sy
    cp1 = (sx + dx * 0.3 + random.uniform(-30, 30), sy + dy * 0.1 + random.uniform(-20, 20))
    cp2 = (sx + dx * 0.7 + random.uniform(-30, 30), sy + dy * 0.9 + random.uniform(-20, 20))

    path = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        x = u**3*sx + 3*u**2*t*cp1[0] + 3*u*t**2*cp2[0] + t**3*ex
        y = u**3*sy + 3*u**2*t*cp1[1] + 3*u*t**2*cp2[1] + t**3*ey
        path.append((x, y))
    return path


# Track last known mouse position across calls for continuity
_last_mouse: dict = {"x": 683.0, "y": 384.0}


async def smooth_mouse_move(page: Page, target_x: float, target_y: float) -> None:
    """
    Move mouse smoothly from last known position to target.
    60 steps, 4-7ms per step = ~300ms total. Visually fluid.
    """
    start = (_last_mouse["x"], _last_mouse["y"])
    path = _cubic_bezier_path(start, (target_x, target_y), steps=60)

    for i, (px, py) in enumerate(path):
        await page.mouse.move(px, py)
        # Slightly faster in the middle of movement, slower at start/end
        # — mimics natural acceleration/deceleration
        t = i / len(path)
        accel = 0.5 - abs(t - 0.5)  # 0 at ends, 0.5 in middle
        delay = 0.007 - accel * 0.003  # 4ms–7ms
        await asyncio.sleep(delay)

    _last_mouse["x"] = target_x
    _last_mouse["y"] = target_y


async def human_move_and_click(page: Page, selector: str, dry_run: bool = False) -> None:
    """
    Find element, move to it smoothly, click with a natural pre-click pause.
    """
    # Try up to 3 times — page may still be rendering
    element = None
    for attempt in range(3):
        element = await page.query_selector(selector)
        if element:
            break
        await asyncio.sleep(0.3)

    if element is None:
        raise ValueError(f"Selector not found: {selector}")

    box = await element.bounding_box()
    if box is None:
        raise ValueError(f"No bounding box for: {selector}")

    # Target centre with small human jitter
    tx = box["x"] + box["width"] / 2 + random.uniform(-4, 4)
    ty = box["y"] + box["height"] / 2 + random.uniform(-3, 3)

    await smooth_mouse_move(page, tx, ty)

    # Brief hover pause — humans don't click instantly on arrival
    await asyncio.sleep(random.uniform(0.06, 0.15))

    if not dry_run:
        await page.mouse.click(tx, ty)
        logger.debug("Clicked %s at (%.0f, %.0f)", selector, tx, ty)
    else:
        logger.debug("[DRY-RUN] Would click: %s", selector)


async def human_click_element(page: Page, element, dry_run: bool = False) -> None:
    """Click a pre-fetched element handle smoothly."""
    box = await element.bounding_box()
    if not box:
        await element.click()
        return
    tx = box["x"] + box["width"] / 2 + random.uniform(-3, 3)
    ty = box["y"] + box["height"] / 2 + random.uniform(-2, 2)
    await smooth_mouse_move(page, tx, ty)
    await asyncio.sleep(random.uniform(0.06, 0.14))
    if not dry_run:
        await page.mouse.click(tx, ty)


async def human_type(page: Page, selector: str, text: str, dry_run: bool = False) -> None:
    """
    Click the field then type each character with natural rhythm.
    Uses keyboard.type which respects the event loop properly.
    """
    await human_move_and_click(page, selector, dry_run=dry_run)
    if not dry_run:
        # Clear existing content
        await page.click(selector, click_count=3)  # select all
        await page.keyboard.press("Backspace")
        await asyncio.sleep(0.1)

        # Type character by character with natural WPM variance
        for char in text:
            await page.keyboard.type(char)
            # 70-160ms per character = ~50-85 WPM
            await asyncio.sleep(random.uniform(0.07, 0.16))

        logger.debug("Typed into %s: %r", selector, text[:20])
    else:
        logger.debug("[DRY-RUN] Would type into %s: %r", selector, text[:20])


async def human_type_element(page: Page, element, text: str, dry_run: bool = False) -> None:
    """Type into a pre-fetched element handle."""
    await human_click_element(page, element, dry_run=dry_run)
    if not dry_run:
        await page.keyboard.press("Control+a")
        await asyncio.sleep(0.05)
        await page.keyboard.press("Backspace")
        await asyncio.sleep(0.08)
        for char in text:
            await page.keyboard.type(char)
            await asyncio.sleep(random.uniform(0.07, 0.15))


async def smooth_scroll(page: Page, direction: str = "down", px: int = 400) -> None:
    """
    Smooth JS scroll — much better looking than mouse.wheel() which is jerky.
    Scrolls in small increments with requestAnimationFrame timing.
    """
    sign = 1 if direction == "down" else -1
    total = px * sign

    # Break into 8 increments for a smooth visual glide
    increments = 8
    step = total // increments
    for _ in range(increments):
        await page.evaluate(f"window.scrollBy({{top: {step}, left: 0, behavior: 'smooth'}})")
        await asyncio.sleep(random.uniform(0.04, 0.08))


async def random_scroll(page: Page, direction: str = "down", amount: int = None) -> None:
    """Smooth scroll wrapper — replaces the old jerky wheel scroll."""
    if amount is None:
        amount = random.randint(250, 500)
    await smooth_scroll(page, direction, amount)


async def human_pause(min_s: float = 0.5, max_s: float = 2.0) -> None:
    """Natural reading/thinking pause."""
    await asyncio.sleep(random.uniform(min_s, max_s))


async def safe_wait_for_selector(
    page: Page,
    selector: str,
    timeout: int = 12000,
    state: str = "visible",
) -> bool:
    try:
        await page.wait_for_selector(selector, timeout=timeout, state=state)
        return True
    except Exception:
        return False


async def wait_for_navigation_settle(page: Page, timeout: int = 5000) -> None:
    """Wait for the page to stop making network requests — content is stable."""
    try:
        await page.wait_for_load_state("networkidle", timeout=timeout)
    except Exception:
        # networkidle can timeout on heavy pages — that's fine
        pass
