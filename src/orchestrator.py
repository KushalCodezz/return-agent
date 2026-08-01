"""
Orchestrator — the brain of the agent system.

Responsibilities:
  1. Load all pending tasks from Excel
  2. Group tasks by platform to minimise browser context switches
  3. For each task:
       a. Mark it In Progress in Excel
       b. Route it to the correct platform agent
       c. On success: write results back, mark Done
       d. On failure: classify error, write back, mark for human review
       e. NEVER abort remaining tasks because one failed
  4. Print a final summary table to stdout
  5. Log everything to file

Partial success is first-class: the orchestrator processes every
line item independently and records the outcome of each one.
"""

import asyncio
import logging
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional

from src.agents.amazon_agent import AmazonAgent
from src.agents.base_agent import BasePlatformAgent
from src.agents.flipkart_agent import FlipkartAgent
from src.browser.engine import BrowserEngine
from src.errors.classifier import apply_error_to_task
from src.excel.reader import load_pending_tasks
from src.excel.writer import write_in_progress, write_task_result
from src.models.return_task import Platform, ReturnTask, ReturnStatus, TaskStatus

logger = logging.getLogger(__name__)


def _build_agent(platform: Platform, engine: BrowserEngine, dry_run: bool) -> BasePlatformAgent:
    """Factory: returns the right agent for the platform."""
    if platform == Platform.AMAZON:
        return AmazonAgent(engine=engine, dry_run=dry_run)
    if platform == Platform.FLIPKART:
        return FlipkartAgent(engine=engine, dry_run=dry_run)
    raise ValueError(f"No agent implemented for platform: {platform}")


class ReturnOrchestrator:
    """
    Main controller. One instance per run.
    """

    def __init__(
        self,
        excel_path: Path,
        headless: bool = False,
        dry_run: bool = False,
        concurrency: int = 1,
        browser_data_dir: Optional[Path] = None,
        screenshot_dir: Optional[Path] = None,
    ):
        self.excel_path = excel_path
        self.headless = headless
        self.dry_run = dry_run
        self.concurrency = concurrency  # platform agents can run in parallel (1 per platform)

        self.engine = BrowserEngine(
            headless=headless,
            user_data_dir=browser_data_dir or Path("./browser_data"),
            screenshot_dir=screenshot_dir or Path("./screenshots"),
        )

        # Stats for the final summary
        self._stats: Dict[str, int] = defaultdict(int)
        self._results: List[ReturnTask] = []

    async def run(self) -> List[ReturnTask]:
        """
        Main execution loop.
        Returns the list of all processed tasks with their final state.
        """
        logger.info("=" * 60)
        logger.info("Return Automation Agent Starting")
        logger.info("Excel: %s | Dry-run: %s | Headless: %s", self.excel_path, self.dry_run, self.headless)
        logger.info("=" * 60)

        start_time = time.monotonic()

        # Load all pending tasks
        tasks = load_pending_tasks(self.excel_path)
        if not tasks:
            logger.info("No pending tasks found. Exiting.")
            return []

        logger.info("Found %d pending tasks", len(tasks))

        # Start browser
        await self.engine.start()

        try:
            # Group tasks by platform so we batch by platform
            tasks_by_platform: Dict[Platform, List[ReturnTask]] = defaultdict(list)
            for task in tasks:
                tasks_by_platform[task.platform].append(task)

            if self.concurrency > 1 and len(tasks_by_platform) > 1:
                # Run platforms in parallel (one coroutine per platform)
                await asyncio.gather(
                    *[
                        self._run_platform_tasks(platform, platform_tasks)
                        for platform, platform_tasks in tasks_by_platform.items()
                    ]
                )
            else:
                # Sequential: one platform at a time
                for platform, platform_tasks in tasks_by_platform.items():
                    await self._run_platform_tasks(platform, platform_tasks)

        finally:
            await self.engine.stop()

        elapsed = time.monotonic() - start_time
        self._print_summary(elapsed)
        return self._results

    async def _run_platform_tasks(
        self, platform: Platform, tasks: List[ReturnTask]
    ) -> None:
        """
        Process all tasks for a single platform sequentially.
        One agent instance per platform — reuses its browser context and login session.
        """
        logger.info(
            "Processing %d tasks for platform: %s", len(tasks), platform.value
        )

        agent = _build_agent(platform, self.engine, self.dry_run)

        for task in tasks:
            await self._process_single_task(agent, task)

    async def _process_single_task(
        self, agent: BasePlatformAgent, task: ReturnTask
    ) -> None:
        """
        Process one line item:
          1. Mark in-progress in Excel
          2. Call agent.process_task()
          3. Write result back regardless of success/failure
        """
        logger.info(
            "--- Starting task: row=%d order=%s sku=%s platform=%s",
            task.row_index, task.order_id, task.sku, task.platform.value,
        )

        # Mark in-progress immediately so a crash doesn't leave it as 'To Do'
        try:
            write_in_progress(self.excel_path, task)
        except Exception as exc:
            logger.warning("Could not mark in-progress for row %d: %s", task.row_index, exc)

        try:
            await agent.process_task(task)
            self._stats["success"] += 1
            logger.info(
                "SUCCESS: row=%d return_id=%s refund=%s",
                task.row_index, task.return_id, task.refund_amount,
            )

        except Exception as exc:
            # Classify the error and stamp the task
            page_text = ""  # page_text pulled from exception context if available
            apply_error_to_task(task, exc, page_text)
            self._stats["failed"] += 1
            logger.error(
                "FAILED: row=%d code=%s detail=%s",
                task.row_index, task.error_code, task.error_detail,
            )

        finally:
            # ALWAYS write back — success or failure
            try:
                write_task_result(self.excel_path, task)
                logger.info("Write-back complete for row=%d", task.row_index)
            except Exception as write_exc:
                logger.critical(
                    "WRITE-BACK FAILED for row=%d: %s — result may be lost!",
                    task.row_index, write_exc,
                )

            self._results.append(task)
            logger.info("--- Finished task: row=%d status=%s", task.row_index, task.task_status)

    def _print_summary(self, elapsed: float) -> None:
        """Print a formatted summary table to stdout and log."""
        total = len(self._results)
        success = self._stats["success"]
        failed = self._stats["failed"]

        summary_lines = [
            "",
            "=" * 60,
            "RETURN AUTOMATION — RUN COMPLETE",
            "=" * 60,
            f"  Total tasks processed : {total}",
            f"  Successful returns    : {success}",
            f"  Failed / Flagged      : {failed}",
            f"  Time elapsed          : {elapsed:.1f}s",
            "-" * 60,
        ]

        # Per-task breakdown
        for task in self._results:
            icon = "✓" if task.task_status == TaskStatus.DONE else "✗"
            line = (
                f"  {icon} [{task.platform.value}] "
                f"Order {task.order_id} | SKU {task.sku} | "
                f"Status: {task.return_status.value if task.return_status else '-'} | "
                f"Return ID: {task.return_id or '-'} | "
                f"Refund: {task.refund_amount or '-'}"
            )
            if task.error_code:
                line += f" | Error: {task.error_code.value}"
            summary_lines.append(line)

        summary_lines.append("=" * 60)

        summary = "\n".join(summary_lines)
        print(summary)
        logger.info(summary)
