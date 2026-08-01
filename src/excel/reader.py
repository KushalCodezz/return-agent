"""
Excel reader — loads pending return tasks from the input workbook.
Expects a sheet named 'Returns' with the canonical column layout.
Handles missing columns gracefully and skips already-completed rows.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import openpyxl
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from src.models.return_task import ErrorCode, Platform, ReturnTask, TaskStatus

logger = logging.getLogger(__name__)

# Canonical column positions (1-indexed, matches Excel template)
COL_PLATFORM = 1
COL_ORDER_ID = 2
COL_PRODUCT_NAME = 3
COL_SKU = 4
COL_RETURN_REASON = 5
COL_RETURN_WINDOW_END = 6
COL_TASK_STATUS = 7
COL_RETURN_ID = 8
COL_RETURN_STATUS = 9
COL_REFUND_AMOUNT = 10
COL_ERROR_CODE = 11
COL_ERROR_DETAIL = 12
COL_TIMESTAMP = 13
COL_LOG_NOTES = 14

HEADER_ROW = 1
DATA_START_ROW = 2


def _parse_date(value) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d")
    except ValueError:
        try:
            return datetime.strptime(str(value).strip(), "%d/%m/%Y")
        except ValueError:
            logger.warning("Could not parse date: %s", value)
            return None


def _parse_platform(value: str) -> Platform:
    normalized = str(value).strip().lower()
    if "amazon" in normalized:
        return Platform.AMAZON
    if "flipkart" in normalized:
        return Platform.FLIPKART
    raise ValueError(f"Unknown platform: {value!r}")


def load_pending_tasks(excel_path: Path, sheet_name: str = "Returns") -> List[ReturnTask]:
    """
    Load all rows where Task Status is 'To Do' or blank.
    Returns a list of ReturnTask dataclasses ready for the orchestrator.
    """
    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found: {excel_path}")

    wb: Workbook = openpyxl.load_workbook(excel_path, data_only=True)

    if sheet_name not in wb.sheetnames:
        raise ValueError(
            f"Sheet '{sheet_name}' not found. Available: {wb.sheetnames}"
        )

    ws: Worksheet = wb[sheet_name]
    tasks: List[ReturnTask] = []

    for row_idx in range(DATA_START_ROW, ws.max_row + 1):
        def cell(col: int):
            val = ws.cell(row=row_idx, column=col).value
            return str(val).strip() if val is not None else ""

        # Skip completely empty rows
        if not cell(COL_ORDER_ID):
            continue

        raw_status = cell(COL_TASK_STATUS)
        task_status_str = raw_status.lower() if raw_status else ""

        # Only process rows that are pending / to-do
        if task_status_str in ("done", "needs human review", "in progress"):
            logger.debug("Skipping row %d — status: %s", row_idx, raw_status)
            continue

        try:
            platform = _parse_platform(cell(COL_PLATFORM))
        except ValueError as exc:
            logger.error("Row %d: %s — skipping", row_idx, exc)
            continue

        task = ReturnTask(
            row_index=row_idx,
            platform=platform,
            order_id=cell(COL_ORDER_ID),
            product_name=cell(COL_PRODUCT_NAME),
            sku=cell(COL_SKU),
            return_reason=cell(COL_RETURN_REASON) or "Did not like the product",
            return_window_end=_parse_date(ws.cell(row=row_idx, column=COL_RETURN_WINDOW_END).value),
            task_status=TaskStatus.TODO,
        )
        tasks.append(task)
        logger.info(
            "Loaded task row=%d platform=%s order=%s sku=%s",
            row_idx, platform, task.order_id, task.sku,
        )

    wb.close()
    logger.info("Total pending tasks loaded: %d", len(tasks))
    return tasks


def create_template(output_path: Path) -> None:
    """Creates a blank Excel template with the correct column headers."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Returns"

    headers = [
        "Platform", "Order ID", "Product Name", "SKU", "Return Reason",
        "Return Window End", "Task Status", "Return ID", "Return Status",
        "Refund Amount", "Error Code", "Error Detail", "Timestamp", "Log Notes",
    ]
    for col_idx, header in enumerate(headers, start=1):
        ws.cell(row=1, column=col_idx, value=header)

    # Sample row
    sample = [
        "Amazon", "408-XXXXXXX-XXXXXXX", "Sample Product", "SKU-001",
        "Defective item", "2026-08-15", "To Do", "", "", "", "", "", "", "",
    ]
    for col_idx, val in enumerate(sample, start=1):
        ws.cell(row=2, column=col_idx, value=val)

    wb.save(output_path)
    logger.info("Template created: %s", output_path)
