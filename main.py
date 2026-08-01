"""
Entry point for the Return Automation Agent.

On every run:
  1. A credential popup appears — enter Amazon email/password + Flipkart phone
  2. Credentials are held in memory only (never written to disk)
  3. Agent logs in, processes all pending Excel rows, writes back results

Usage:
    python main.py                                   # uses data/returns.xlsx
    python main.py --excel path/to/returns.xlsx
    python main.py --dry-run                         # no returns submitted
    python main.py --headless                        # invisible browser
    python main.py --template                        # create blank Excel template
    python main.py --platform amazon                 # only Amazon rows
    python main.py --platform flipkart               # only Flipkart rows
"""

import argparse
import asyncio
import logging
import os
import sys
from pathlib import Path

# ── Load .env if it exists (optional — popup handles it otherwise) ──────────
from dotenv import load_dotenv
load_dotenv()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Return Automation Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--excel",    "-e", type=Path, default=Path("data/returns.xlsx"))
    parser.add_argument("--dry-run",  "-d", action="store_true")
    parser.add_argument("--headless",       action="store_true")
    parser.add_argument("--concurrency", "-c", type=int, default=1, choices=[1, 2])
    parser.add_argument("--template",       action="store_true")
    parser.add_argument("--platform",       choices=["amazon", "flipkart", "both"], default="both")
    parser.add_argument("--log-dir",  type=Path, default=Path("logs"))
    parser.add_argument("--no-popup",       action="store_true",
                        help="Skip credential popup (use .env / env vars instead)")
    return parser.parse_args()


def configure_logging(log_dir: Path) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    fmt     = "[%(asctime)s] %(levelname)-8s %(name)s — %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"
    handlers = [
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_dir / "agent_run.log", encoding="utf-8"),
    ]
    logging.basicConfig(level=logging.DEBUG, format=fmt, datefmt=datefmt, handlers=handlers)
    logging.getLogger("playwright").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)


def _detect_platforms(excel_path: Path) -> list:
    """Read the Excel to see which platforms have pending tasks."""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(excel_path, data_only=True)
        ws = wb["Returns"]
        platforms = set()
        for row in ws.iter_rows(min_row=2, values_only=True):
            status = str(row[6]).strip().lower() if row[6] else ""
            if status in ("to do", ""):
                p = str(row[0]).strip().lower() if row[0] else ""
                if "amazon"   in p: platforms.add("Amazon")
                if "flipkart" in p: platforms.add("Flipkart")
        wb.close()
        return sorted(platforms)
    except Exception:
        return ["Amazon", "Flipkart"]


async def run_agent(args, creds) -> int:
    """Core async agent loop — called after credentials are collected."""
    from src.excel.reader import load_pending_tasks
    from src.orchestrator import ReturnOrchestrator
    from src.models.return_task import TaskStatus, Platform

    logger = logging.getLogger("main")

    # Filter by platform arg
    tasks = load_pending_tasks(args.excel)
    if args.platform != "both":
        target = Platform.AMAZON if args.platform == "amazon" else Platform.FLIPKART
        tasks = [t for t in tasks if t.platform == target]

    if not tasks:
        logger.info("No pending tasks found. Exiting.")
        return 0

    logger.info("Starting agent for %d task(s)", len(tasks))

    orchestrator = ReturnOrchestrator(
        excel_path=args.excel,
        headless=args.headless,
        dry_run=args.dry_run,
        concurrency=args.concurrency,
        browser_data_dir=Path("browser_data"),
        screenshot_dir=Path("screenshots"),
    )

    results = await orchestrator.run()

    needs_review = any(r.task_status == TaskStatus.NEEDS_REVIEW for r in results)
    return 1 if needs_review else 0


def main() -> int:
    args = parse_args()
    configure_logging(args.log_dir)
    logger = logging.getLogger("main")

    Path("screenshots").mkdir(exist_ok=True)
    Path("browser_data").mkdir(exist_ok=True)

    # ── Template mode ────────────────────────────────────────────────────
    if args.template:
        from src.excel.reader import create_template
        args.excel.parent.mkdir(parents=True, exist_ok=True)
        create_template(args.excel)
        print(f"Template created: {args.excel}")
        return 0

    # ── Validate Excel ───────────────────────────────────────────────────
    if not args.excel.exists():
        logger.error("Excel file not found: %s", args.excel)
        logger.info("Run with --template to create a blank template first.")
        return 1

    # ── Credential popup ─────────────────────────────────────────────────
    vault = None

    if not args.no_popup:
        platforms_needed = _detect_platforms(args.excel)
        if args.platform == "amazon":
            platforms_needed = ["Amazon"]
        elif args.platform == "flipkart":
            platforms_needed = ["Flipkart"]

        if not platforms_needed:
            logger.info("No pending tasks — nothing to do.")
            return 0

        from src.ui.credential_popup import collect_credentials
        from src.security.vault import get_vault, wipe_vault

        vault = collect_credentials(platforms=platforms_needed)

        if vault is None:
            logger.info("User cancelled — exiting.")
            print("\n  Agent cancelled.")
            return 0

        # Log masked values only — never plaintext
        logger.info("Credentials received: email=%s phone=%s",
                    vault.masked("amazon_email"),
                    vault.masked("flipkart_phone"))
    else:
        # No-popup mode: load from env into vault silently
        from src.security.vault import get_vault
        vault = get_vault()
        vault.store("amazon_email",    os.getenv("AMAZON_EMAIL", ""))
        vault.store("amazon_password", os.getenv("AMAZON_PASSWORD", ""))
        vault.store("flipkart_phone",  os.getenv("FLIPKART_PHONE", "9205359199"))

    if args.dry_run:
        logger.info("DRY-RUN mode — no returns will be submitted")

    # ── Run the async agent ──────────────────────────────────────────────
    try:
        return asyncio.run(run_agent(args, vault))
    finally:
        # Wipe vault regardless of success/failure
        from src.security.vault import wipe_vault
        wipe_vault()
        logger.info("Credential vault wiped.")


if __name__ == "__main__":
    sys.exit(main())
